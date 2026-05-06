import json
import requests
import logging
from schemas.research_plan import ResearchPlan
from tools.config_loader import load_settings, load_prompts

logger = logging.getLogger(__name__)

settings = load_settings()
prompts = load_prompts()


class PlannerAgent:

    def run(self, query: str) -> ResearchPlan:
        try:
            prompt = prompts["planner"] + "\n\nQuery:\n" + query

            payload = {
                "model": settings["llm"]["model"],
                "prompt": prompt,
                "stream": False
            }

            r = requests.post(settings["llm"]["base_url"], json=payload, timeout=120)
            r.raise_for_status()  # Raise exception for HTTP errors

            response_json = r.json()
            
            # Handle different response formats
            if "response" not in response_json:
                logger.error(f"Unexpected API response format. Keys: {response_json.keys()}")
                raise KeyError(f"Expected 'response' key in API response, got: {response_json.keys()}")
            
            text = response_json["response"]
            
            if not text or not text.strip():
                logger.error("Empty response from LLM")
                raise ValueError("LLM returned empty response")

            data = json.loads(text)

            return ResearchPlan(**data)
        
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code if hasattr(e, 'response') else 'Unknown'
            logger.error(f"HTTP Error {status_code}: {str(e)}")
            
            if status_code == 404:
                logger.error(f"Ollama endpoint not found. Make sure:")
                logger.error(f"  1. Ollama is running (ollama serve)")
                logger.error(f"  2. Model is downloaded (ollama pull {settings['llm']['model']})")
                logger.error(f"  3. Endpoint is correct: {settings['llm']['base_url']}")
                raise ConnectionError(
                    f"404 Not Found at {settings['llm']['base_url']}\n"
                    f"Ollama may not be running or the model '{settings['llm']['model']}' is not loaded.\n"
                    f"Try: ollama pull {settings['llm']['model']} && ollama serve"
                ) from e
            else:
                logger.error(f"HTTP {status_code}: {str(e)}")
                raise ConnectionError(f"HTTP {status_code} error from Ollama: {str(e)}") from e
        
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error to LLM server: {str(e)}")
            logger.error(f"Make sure Ollama is running at {settings['llm']['base_url']}")
            raise ConnectionError(f"Cannot connect to LLM at {settings['llm']['base_url']}. Is Ollama running?") from e
        
        except requests.exceptions.Timeout as e:
            logger.error(f"LLM request timed out: {str(e)}")
            raise TimeoutError("LLM request timed out after 120 seconds") from e
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {str(e)}")
            logger.error(f"Raw response: {text if 'text' in locals() else 'N/A'}")
            
            # Try to extract JSON from the response if it's embedded in text
            if 'text' in locals():
                logger.info("Attempting to extract JSON from formatted response...")
                try:
                    extracted_data = self._extract_json_from_text(text)
                    if extracted_data:
                        return ResearchPlan(**extracted_data)
                except Exception as extract_err:
                    logger.error(f"JSON extraction also failed: {str(extract_err)}")
            
            # Fallback: create a default plan from the query
            logger.warning("Creating fallback plan from query...")
            return self._create_fallback_plan(query)
        
        except Exception as e:
            logger.error(f"Error in PlannerAgent.run: {str(e)}")
            raise
    
    def _create_fallback_plan(self, query: str) -> ResearchPlan:
        """Create a default research plan when LLM fails to return JSON"""
        logger.info(f"Creating fallback plan for query: {query}")
        
        # Ensure query is not empty
        if not query or not query.strip():
            query = "research topic"
        
        # Generate simple subtopics and search queries from the main query
        subtopics = [
            f"{query}: Overview and Introduction",
            f"{query}: Current Research and Methods",
            f"{query}: Applications and Use Cases",
            f"{query}: Challenges and Future Directions"
        ]
        
        search_queries = [
            query,
            f"{query} research",
            f"{query} review",
            f"{query} applications",
            f"{query} recent advances"
        ]
        
        data = {
            "original_query": query,
            "route": "literature",
            "subtopics": subtopics,
            "search_queries": search_queries,
            "max_papers": 50
        }
        
        logger.info(f"Fallback plan created with {len(subtopics)} subtopics")
        return ResearchPlan(**data)
    
    def _extract_json_from_text(self, text: str) -> dict:
        """Extract JSON from any response format the LLM returns"""
        import re
        
        # Check if response is instructional text (not a valid plan)
        if self._is_instructional_response(text):
            logger.info("LLM returned instructional text instead of plan")
            return None
        
        # Method 1: Try direct JSON parse
        try:
            data = json.loads(text)
            return self._normalize_fields(data)
        except json.JSONDecodeError:
            pass
        
        # Method 2: Find JSON object in text
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
                return self._normalize_fields(data)
            except json.JSONDecodeError:
                pass
        
        # Method 3: Parse structured text (subtopics, queries, etc.)
        logger.info("Attempting to parse structured text response...")
        try:
            return self._parse_structured_text(text)
        except Exception as e:
            logger.debug(f"Structured text parsing failed: {e}")
        
        # Method 4: Try markdown code block
        code_block_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
        if code_block_match:
            try:
                data = json.loads(code_block_match.group(1))
                return self._normalize_fields(data)
            except json.JSONDecodeError:
                pass
        
        # Method 5: If response contains the original query, treat it as a valid response
        # and extract what we can
        if text and len(text) > 50:
            logger.info("LLM returned text format - attempting to extract structure...")
            try:
                return self._parse_any_format(text)
            except Exception as e:
                logger.debug(f"Any-format parsing failed: {e}")
        
        return None
    
    def _is_instructional_response(self, text: str) -> bool:
        """Check if the response is instructional text rather than a plan"""
        instructional_indicators = [
            "to generate",
            "follow these steps",
            "you can follow",
            "how to",
            "here's how",
            "steps to",
            "example:",
            "for instance"
        ]
        
        text_lower = text.lower()
        score = sum(1 for indicator in instructional_indicators if indicator in text_lower)
        
        # If multiple instructional indicators found, it's likely not a plan
        return score >= 2
    
    def _parse_any_format(self, text: str) -> dict:
        """Parse any text format into a research plan"""
        import re
        
        data = {
            "original_query": "",
            "route": "literature",
            "subtopics": [],
            "search_queries": [],
            "max_papers": 50
        }
        
        lines = text.strip().split('\n')
        
        # Try to extract subtopics (various patterns)
        subtopic_patterns = [
            r'(?:Subtopic|Topic)\s*[\d:]+[""]?([^"\n]+)',  # Subtopic 1: "Title"
            r'[-•*]\s*(?:Subtopic|Topic)\s*\d*[:.]?\s*[""]?([^"\n]+)',  # - Subtopic 1: Title
            r'\d+[.)]\s*[""]?([^"\n]+)',  # 1. "Title"
        ]
        
        for pattern in subtopic_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                data["subtopics"] = [m.strip().strip('"').strip() for m in matches if len(m.strip()) > 10]
                break
        
        # Try to extract search queries
        query_patterns = [
            r'Search query:\s*[""]?([^"\n]+)',
            r'Query\s*\d*:\s*[""]?([^"\n]+)',
            r'\d+\.\s*Query\s*\d*:\s*[""]?([^"\n]+)',
        ]
        
        for pattern in query_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                data["search_queries"] = [m.strip().strip('"').strip() for m in matches if len(m.strip()) > 5]
                break
        
        # Try to find max_papers
        max_match = re.search(r'(?:max|maximum)\s*(?:papers?|results?)?\s*[:=]?\s*(\d+)', text, re.IGNORECASE)
        if max_match:
            data["max_papers"] = int(max_match.group(1))
        
        # Try to find route
        if 'datascience' in text.lower() or 'experiment' in text.lower() or 'benchmark' in text.lower():
            data["route"] = "datascience"
        
        # Validate we got something useful
        if not data["subtopics"] and not data["search_queries"]:
            raise ValueError("Could not extract any structure from response")
        
        # Ensure we have subtopics
        if not data["subtopics"]:
            data["subtopics"] = ["General Overview", "Current Research", "Applications", "Future Directions"]
        
        # Ensure we have search queries
        if not data["search_queries"]:
            data["search_queries"] = [data["original_query"]] * 5
        
        # Limit to 5 search queries
        data["search_queries"] = data["search_queries"][:5]
        
        logger.info(f"Parsed response: {len(data['subtopics'])} subtopics, {len(data['search_queries'])} queries")
        return data
    
    def _parse_structured_text(self, text: str) -> dict:
        """Parse the structured text format into JSON"""
        import re
        
        data = {
            "original_query": "",
            "route": "literature",
            "subtopics": [],
            "search_queries": [],
            "max_papers": 20
        }
        
        lines = text.strip().split('\n')
        
        # Extract original query - look for patterns like "query, "What are some effective ways..."
        query_match = re.search(r'[""]([^""]+)[""]', text)
        if query_match:
            data["original_query"] = query_match.group(1).strip()
        
        # Extract max papers
        max_papers_match = re.search(r'Maximum number of papers.*?(\d+)', text, re.IGNORECASE)
        if max_papers_match:
            data["max_papers"] = int(max_papers_match.group(1))
        
        # Extract subtopics - look for "Subtopic X" or "- Subtopic" patterns
        subtopic_pattern = r'(?:Subtopic\s*\d+|[-•*]\s*Subtopic)\s*\d*\s*\(Literature\):\s*[""]?([^"\n]+)'
        subtopics = re.findall(subtopic_pattern, text, re.IGNORECASE)
        if subtopics:
            data["subtopics"] = [s.strip().strip('"') for s in subtopics]
        
        # Extract search queries - look for numbered queries like "1. Query 1:" or "Query 1:"
        query_pattern = r'(?:Query\s*(\d+)|(\d+)\.\s*Query)\s*\d*:\s*[""]?([^"\n]+)'
        queries = re.findall(query_pattern, text, re.IGNORECASE)
        if queries:
            for q in queries:
                # q[2] contains the query text (the third group)
                query_text = q[2].strip().strip('"')
                if query_text and query_text not in data["search_queries"]:
                    data["search_queries"].append(query_text)
        
        # If no queries found with above pattern, try alternative
        if not data["search_queries"]:
            alt_query_pattern = r'Search query:\s*[""]?([^"\n]+)'
            alt_queries = re.findall(alt_query_pattern, text, re.IGNORECASE)
            if alt_queries:
                data["search_queries"] = [q.strip().strip('"') for q in alt_queries[:5]]
        
        # Validate we got meaningful data
        if not data["original_query"] or not data["subtopics"]:
            raise ValueError("Could not extract required fields from text")
        
        # Limit to 5 search queries
        data["search_queries"] = data["search_queries"][:5]
        
        # Ensure we have at least some search queries
        if not data["search_queries"]:
            data["search_queries"] = [data["original_query"]]
        
        logger.info(f"Successfully parsed structured text: {len(data['subtopics'])} subtopics, {len(data['search_queries'])} queries")
        return data


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    agent = PlannerAgent()

    plan = agent.run("transformer models for medical imaging")

    print(plan)