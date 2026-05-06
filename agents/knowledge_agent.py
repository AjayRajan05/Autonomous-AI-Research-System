import json
import requests
import logging
from schemas.knowledge_node import KnowledgeNode
from tools.config_loader import load_settings, load_prompts
from memory.vector_store import VectorStore
from tools.citation_graph import CitationGraph

settings = load_settings()
prompts = load_prompts()
logger = logging.getLogger(__name__)

class KnowledgeAgent:

    def __init__(self):
        self.graph = CitationGraph()
        self.vector_store = VectorStore()

    def build(self, papers):

        for paper in papers:

            self.graph.add_paper(paper)

        return self.graph

    def store(self, papers):

        for paper in papers:
            self.vector_store.add_paper(paper)

    def run(self, papers):

        nodes = []
        processed_count = 0
        max_papers = min(10, len(papers))  # Limit to prevent timeout
        
        logger.info(f"Starting knowledge extraction for {max_papers} papers (limited from {len(papers)})")

        for p in papers[:max_papers]:

            processed_count += 1
            logger.info(f"Processing paper {processed_count}/{max_papers}: {p.title[:50]}...")

            # Get text from multiple sources with fallbacks
            text = ""
            
            # Try to get from sections first
            if hasattr(p, 'sections') and p.sections:
                text = (
                    p.sections.get("abstract", "")
                    + p.sections.get("introduction", "")
                    + p.sections.get("methods", "")
                    + p.sections.get("results", "")
                    + p.sections.get("conclusion", "")
                )
            
            # Fallback to abstract if sections are empty
            if not text.strip() and hasattr(p, 'abstract') and p.abstract:
                text = p.abstract
                logger.info(f"Using abstract as fallback for paper {processed_count}")
            
            # Final fallback to title
            if not text.strip():
                text = p.title
                logger.warning(f"Using title as final fallback for paper {processed_count}")

            # Limit text length to prevent timeout
            if len(text) > 2000:
                text = text[:2000] + "..."

            # Only proceed if we have meaningful content
            if len(text.strip()) < 50:
                logger.warning(f"Insufficient content for paper {processed_count}, skipping")
                continue

            prompt = prompts["knowledge_extractor"] + "\n\n" + text

            payload = {
                "model": settings["llm"]["model"],
                "prompt": prompt,
                "stream": False
            }

            try:
                r = requests.post(settings["llm"]["base_url"], json=payload, timeout=60)
                r.raise_for_status()

                response_json = r.json()
                response_text = response_json.get("response", "")

                if not response_text:
                    logger.warning("Empty response from LLM")
                    continue

                try:
                    data = json.loads(response_text)
                    
                    # Ensure all fields have correct types for KnowledgeNode schema
                    if isinstance(data, dict):
                        # Fix paper_id if it's None
                        if 'paper_id' not in data or data['paper_id'] is None:
                            data['paper_id'] = p.id
                        
                        # Ensure claims is a list of strings
                        if 'claims' not in data or not isinstance(data['claims'], list):
                            data['claims'] = ["Knowledge extraction failed"]
                        else:
                            data['claims'] = [str(claim) for claim in data['claims'] if claim]
                        
                        # Ensure datasets is a list of strings
                        if 'datasets' not in data or not isinstance(data['datasets'], list):
                            data['datasets'] = []
                        else:
                            data['datasets'] = [str(ds) for ds in data['datasets'] if ds]
                        
                        # Ensure models is a list of strings
                        if 'models' not in data or not isinstance(data['models'], list):
                            data['models'] = []
                        else:
                            data['models'] = [str(model) for model in data['models'] if model]
                        
                        # Ensure metrics is a dict with string keys and float values
                        if 'metrics' not in data or not isinstance(data['metrics'], dict):
                            data['metrics'] = {}
                        else:
                            clean_metrics = {}
                            for key, value in data['metrics'].items():
                                try:
                                    clean_metrics[str(key)] = float(value)
                                except (ValueError, TypeError):
                                    pass
                            data['metrics'] = clean_metrics
                        
                        # Ensure limitations is a list of strings
                        if 'limitations' not in data or not isinstance(data['limitations'], list):
                            data['limitations'] = ["No limitations identified"]
                        else:
                            data['limitations'] = [str(limitation) for limitation in data['limitations'] if limitation]
                    
                    nodes.append(KnowledgeNode(**data))
                    logger.info(f"Successfully extracted knowledge from paper {processed_count}")
                except json.JSONDecodeError as e:
                    logger.warning(f"Failed to parse knowledge extraction JSON: {e}")
                    logger.warning(f"Raw response: {response_text[:200]}...")
                    # Create a basic knowledge node as fallback
                    fallback_data = {
                        "paper_id": p.id,
                        "claims": ["Knowledge extraction failed"],
                        "datasets": [],
                        "models": [],
                        "metrics": {},
                        "limitations": ["Parsing error"]
                    }
                    nodes.append(KnowledgeNode(**fallback_data))
                except Exception as e:
                    logger.error(f"Error creating KnowledgeNode: {e}")
                    # Create fallback node
                    fallback_data = {
                        "paper_id": p.id,
                        "claims": ["Knowledge extraction error"],
                        "datasets": [],
                        "models": [],
                        "metrics": {},
                        "limitations": [str(e)]
                    }
                    nodes.append(KnowledgeNode(**fallback_data))

            except requests.exceptions.Timeout:
                logger.warning(f"Knowledge extraction timed out for paper {processed_count}, using fallback")
                fallback_data = {
                    "paper_id": p.id,
                    "claims": ["Processing timed out"],
                    "datasets": [],
                    "models": [],
                    "metrics": {},
                    "limitations": ["Timeout error"]
                }
                nodes.append(KnowledgeNode(**fallback_data))
            except Exception as e:
                logger.error(f"Error processing paper {processed_count}: {e}")

        logger.info(f"Knowledge extraction completed. Processed {processed_count} papers, created {len(nodes)} knowledge nodes")
        return nodes

    def top_papers(self):

        return sorted(
            self.graph.in_degree,
            key=lambda x: x[1],
            reverse=True
        )[:10]