import logging
from tools.arxiv_search import search

logger = logging.getLogger(__name__)


class ExplorationAgent:

    def __init__(self, max_depth=2):
        self.max_depth = max_depth

    def explore(self, seed_papers):
        """Explore related papers recursively"""
        try:
            explored_titles = set()
            all_papers = list(seed_papers)  # Start with seed papers
            
            logger.info(f"Starting exploration with {len(seed_papers)} seed papers, max_depth={self.max_depth}")
            
            frontier = list(seed_papers)
            
            for depth in range(self.max_depth):
                logger.info(f"Exploration depth {depth + 1}/{self.max_depth}")
                
                new_frontier = []
                
                for paper in frontier:
                    try:
                        # Get paper title safely
                        title = getattr(paper, 'title', getattr(paper, 'title', 'unknown'))
                        
                        if title in explored_titles:
                            continue
                        
                        explored_titles.add(title)
                        
                        # Extract key terms from title for more focused search
                        key_terms = self._extract_key_terms(title)
                        search_query = " ".join(key_terms) if key_terms else title
                        related_papers = search(search_query)
                        
                        for related_paper in related_papers:
                            related_title = getattr(related_paper, 'title', getattr(related_paper, 'title', 'unknown'))
                            
                            if related_title not in explored_titles:
                                new_frontier.append(related_paper)
                        
                        logger.info(f"Found {len(related_papers)} related papers for: {title[:50]}...")
                        
                    except Exception as e:
                        logger.warning(f"Error exploring paper: {str(e)}")
                        continue
                
                frontier = new_frontier
                
                if not frontier:
                    logger.info(f"No new papers found at depth {depth + 1}, stopping exploration")
                    break
            
            # Combine all papers and remove duplicates
            final_papers = self._deduplicate_exploration(all_papers + frontier)
            
            logger.info(f"Exploration completed. Found {len(final_papers)} total papers")
            return final_papers
            
        except Exception as e:
            logger.error(f"Error in ExplorationAgent.explore: {str(e)}")
            return seed_papers  # Return original papers on error
    
    def _deduplicate_exploration(self, papers):
        """Remove duplicates from exploration results"""
        try:
            seen_titles = set()
            unique_papers = []
            
            for paper in papers:
                title = getattr(paper, 'title', getattr(paper, 'title', 'unknown'))
                
                if title not in seen_titles:
                    seen_titles.add(title)
                    unique_papers.append(paper)
            
            return unique_papers
            
        except Exception as e:
            logger.error(f"Error in exploration deduplication: {str(e)}")
            return papers[:50]  # Fallback limitation
    
    def _extract_key_terms(self, title):
        """Extract key terms from paper title for better search relevance"""
        try:
            # Simple keyword extraction - remove common words and keep technical terms
            import re
            
            # Convert to lowercase and split
            words = re.findall(r'\b[a-zA-Z]{3,}\b', title.lower())
            
            # Filter out common stop words
            stop_words = {
                'the', 'and', 'for', 'with', 'are', 'was', 'were', 'been', 'have', 'has', 
                'had', 'this', 'that', 'these', 'those', 'from', 'they', 'them', 
                'their', 'what', 'when', 'where', 'why', 'how', 'who', 'which',
                'will', 'would', 'could', 'should', 'may', 'might', 'can', 'shall',
                'paper', 'study', 'analysis', 'approach', 'method', 'system', 'model'
            }
            
            # Keep meaningful technical terms
            key_terms = [word for word in words if word not in stop_words and len(word) > 3]
            
            # Return first few key terms to maintain focus
            return key_terms[:3]
            
        except Exception as e:
            logger.warning(f"Error extracting key terms: {e}")
            return []