import logging
from typing import List, Dict, Any
from tools.arxiv_search import search as arxiv_search
from tools.semantic_scholar import search as ss_search
from rapidfuzz import fuzz
from schemas.paper import Paper
from agents.query_analyzer import QueryAnalyzer

logger = logging.getLogger(__name__)


class RetrievalAgent:
    """Enhanced retrieval with semantic understanding and multi-database search"""

    def __init__(self):
        self.query_analyzer = QueryAnalyzer()
        self.sources = {
            'arxiv': arxiv_search,
            'semantic_scholar': ss_search,
            # Add more sources as needed
            # 'pubmed': pubmed_search,  # To be implemented
            # 'google_scholar': gs_search,  # To be implemented
        }

    def run(self, plan) -> List[Paper]:
        """
        Retrieve papers using semantic query analysis and multi-database search
        
        Args:
            plan: Research plan with query information
            
        Returns:
            List of relevant papers with credibility scores
        """
        try:
            # Get original query
            original_query = getattr(plan, 'original_query', 'research')
            max_papers = getattr(plan, 'max_papers', 50)
            
            logger.info(f"Starting semantic-enhanced retrieval for query: {original_query}")
            
            # Perform semantic query analysis
            query_analysis = self.query_analyzer.analyze_query(original_query)
            
            # Generate multiple search queries
            search_queries = self.query_analyzer.generate_search_queries(query_analysis)
            
            logger.info(f"Generated {len(search_queries)} semantic search queries")
            logger.info(f"Query intent: {query_analysis['intent']}")
            logger.info(f"Identified domains: {query_analysis['domains']}")
            
            # Search across multiple databases
            all_papers = []
            source_counts = {}
            
            for query in search_queries:
                papers_from_query = self._search_all_sources(query, source_counts)
                all_papers.extend(papers_from_query)
            
            # Remove duplicates and evaluate credibility
            unique_papers = self._deduplicate_papers(all_papers)
            scored_papers = self._evaluate_source_credibility(unique_papers, source_counts)
            
            # Sort by relevance and credibility
            final_papers = self._rank_by_relevance(scored_papers, query_analysis)
            
            # Limit results
            final_papers = final_papers[:max_papers]
            
            logger.info(f"Retrieved {len(final_papers)} high-quality papers from {len(search_queries)} queries")
            logger.info(f"Source distribution: {source_counts}")
            
            return final_papers
            
        except Exception as e:
            logger.error(f"Error in RetrievalAgent.run: {str(e)}")
            return []
    
    def _search_all_sources(self, query: str, source_counts: Dict[str, int]) -> List[Paper]:
        """Search query across all available sources"""
        papers = []
        
        for source_name, search_func in self.sources.items():
            try:
                # Dynamic paper allocation based on source reliability
                max_papers_per_source = 10 if source_name == 'arxiv' else 5
                
                source_papers = search_func(query, max_papers_per_source)
                papers.extend(source_papers)
                
                # Count papers from each source
                source_counts[source_name] = source_counts.get(source_name, 0) + len(source_papers)
                
                logger.debug(f"Found {len(source_papers)} papers from {source_name} for query: {query}")
                
            except Exception as e:
                logger.warning(f"Error searching {source_name} for query '{query}': {str(e)}")
                continue
        
        return papers
    
    def _evaluate_source_credibility(self, papers: List[Paper], source_counts: Dict[str, int]) -> List[Dict]:
        """Evaluate paper credibility based on source and other factors"""
        scored_papers = []
        
        for paper in papers:
            credibility_score = 0.0
            
            # Source credibility weights
            source_weights = {
                'arxiv': 0.8,           # Peer-reviewed preprints
                'semantic_scholar': 0.9,   # Academic database
                'pubmed': 0.95,          # Medical literature (when implemented)
                'google_scholar': 0.85     # Broad academic search (when implemented)
            }
            
            source_score = source_weights.get(paper.source, 0.5)
            credibility_score += source_score * 0.4
            
            # Year recency (newer papers get higher scores)
            if hasattr(paper, 'year') and paper.year:
                current_year = 2024
                recency_score = max(0, 1 - (current_year - paper.year) / 20)
                credibility_score += recency_score * 0.3
            
            # Citation count (if available)
            if hasattr(paper, 'citation_count'):
                citation_score = min(1.0, paper.citation_count / 1000)
                credibility_score += citation_score * 0.3
            
            scored_papers.append({
                'paper': paper,
                'credibility_score': credibility_score,
                'source_weight': source_score
            })
        
        return scored_papers
    
    def _rank_by_relevance(self, scored_papers: List[Dict], query_analysis: Dict) -> List[Paper]:
        """Rank papers by relevance to query"""
        # Sort by credibility score first
        scored_papers.sort(key=lambda x: x['credibility_score'], reverse=True)
        
        # Extract papers in ranked order
        ranked_papers = [item['paper'] for item in scored_papers]
        
        return ranked_papers
    
    def _deduplicate_papers(self, papers):
        """Remove duplicate papers based on title similarity"""
        try:
            unique_papers = {}
            
            for paper in papers:
                if not hasattr(paper, 'title') or not paper.title:
                    continue
                    
                title_lower = paper.title.lower()
                
                # Check for similar titles
                is_duplicate = False
                for existing_title in unique_papers.keys():
                    similarity = fuzz.ratio(title_lower, existing_title)
                    if similarity > 90:  # High similarity threshold
                        is_duplicate = True
                        break
                
                if not is_duplicate:
                    unique_papers[title_lower] = paper
            
            return list(unique_papers.values())
            
        except Exception as e:
            logger.error(f"Error in deduplication: {str(e)}")
            return papers[:10]  # Fallback to first 10 papers