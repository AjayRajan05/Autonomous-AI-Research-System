"""
Query Analyzer Agent

Implements NLP-based semantic understanding of user queries
instead of simple keyword matching.
"""

import logging
import re
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import numpy as np

logger = logging.getLogger(__name__)


class QueryAnalyzer:
    """Advanced query understanding using NLP and semantic analysis"""
    
    def __init__(self):
        # Load semantic model for query understanding
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Domain-specific keyword mappings
        self.domain_keywords = {
            'agriculture': [
                'farming', 'crop', 'agricultural', 'harvest', 'irrigation', 
                'soil', 'pesticide', 'fertilizer', 'livestock', 'precision agriculture',
                'smart farming', 'agri-tech', 'crop yield', 'farm automation'
            ],
            'medical': [
                'diagnosis', 'treatment', 'patient', 'clinical', 'medical', 'healthcare',
                'disease', 'therapy', 'medicine', 'hospital', 'diagnostic'
            ],
            'technology': [
                'ai', 'artificial intelligence', 'machine learning', 'deep learning',
                'neural network', 'algorithm', 'automation', 'robotics', 'computer vision'
            ]
        }
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Perform comprehensive semantic analysis of user query
        
        Returns:
            Dict containing query analysis results
        """
        try:
            analysis = {
                'original_query': query,
                'cleaned_query': self._clean_query(query),
                'intent': self._extract_intent(query),
                'domains': self._identify_domains(query),
                'key_concepts': self._extract_key_concepts(query),
                'temporal_aspect': self._extract_temporal_aspect(query),
                'geographic_scope': self._extract_geographic_scope(query),
                'research_type': self._identify_research_type(query),
                'semantic_embedding': self._get_semantic_embedding(query)
            }
            
            logger.info(f"Query analysis completed: {analysis['intent']}")
            return analysis
            
        except Exception as e:
            logger.error(f"Error in query analysis: {e}")
            return self._fallback_analysis(query)
    
    def _clean_query(self, query: str) -> str:
        """Clean and normalize query text"""
        # Remove special characters, normalize whitespace
        cleaned = re.sub(r'[^\w\s]', ' ', query.lower())
        cleaned = re.sub(r'\s+', ' ', cleaned.strip())
        return cleaned
    
    def _extract_intent(self, query: str) -> str:
        """Extract user intent from query"""
        intent_patterns = {
            'trend_analysis': [
                'trends', 'current', 'latest', 'recent', 'emerging', 'developments',
                'state of the art', 'advances', 'progress'
            ],
            'comparison': [
                'compare', 'versus', 'vs', 'difference', 'better', 'best',
                'evaluation', 'assessment', 'review'
            ],
            'methodology': [
                'how to', 'methods', 'approach', 'technique', 'procedure',
                'implementation', 'framework'
            ],
            'survey': [
                'overview', 'survey', 'landscape', 'comprehensive', 'summary',
                'what are', 'list of', 'catalog'
            ]
        }
        
        query_lower = query.lower()
        for intent, patterns in intent_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                return intent
        
        return 'general_research'
    
    def _identify_domains(self, query: str) -> List[str]:
        """Identify research domains from query"""
        query_lower = query.lower()
        identified_domains = []
        
        for domain, keywords in self.domain_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                identified_domains.append(domain)
        
        return identified_domains if identified_domains else ['general']
    
    def _extract_key_concepts(self, query: str) -> List[str]:
        """Extract key concepts using NLP techniques"""
        # Simple concept extraction - can be enhanced with spaCy
        concepts = []
        
        # Extract noun phrases and technical terms
        words = query.lower().split()
        # Filter out stop words
        stop_words = {'the', 'and', 'for', 'with', 'are', 'was', 'were', 'been', 
                     'have', 'has', 'had', 'this', 'that', 'these', 'those'}
        
        concepts = [word for word in words if len(word) > 3 and word not in stop_words]
        
        return concepts[:10]  # Limit to top 10 concepts
    
    def _extract_temporal_aspect(self, query: str) -> str:
        """Extract temporal aspects from query"""
        temporal_patterns = {
            'current': ['current', 'latest', 'recent', 'today', 'now', 'present'],
            'historical': ['historical', 'past', 'previous', 'former', 'history'],
            'future': ['future', 'upcoming', 'next', 'tomorrow', 'emerging'],
            'timeless': ['overview', 'survey', 'comprehensive', 'general']
        }
        
        query_lower = query.lower()
        for aspect, patterns in temporal_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                return aspect
        
        return 'timeless'
    
    def _extract_geographic_scope(self, query: str) -> str:
        """Extract geographic scope from query"""
        geographic_patterns = {
            'global': ['global', 'worldwide', 'international'],
            'regional': ['europe', 'asia', 'america', 'africa', 'european', 'asian'],
            'national': ['us', 'usa', 'uk', 'germany', 'france', 'japan'],
            'local': ['local', 'city', 'community', 'municipal']
        }
        
        query_lower = query.lower()
        for scope, patterns in geographic_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                return scope
        
        return 'unspecified'
    
    def _identify_research_type(self, query: str) -> str:
        """Identify type of research requested"""
        research_types = {
            'literature_review': ['literature review', 'survey', 'overview', 'summary'],
            'comparative_study': ['comparison', 'compare', 'versus', 'evaluation'],
            'case_study': ['case study', 'example', 'implementation', 'application'],
            'theoretical': ['theory', 'framework', 'model', 'approach'],
            'empirical': ['experiment', 'results', 'data', 'analysis', 'findings']
        }
        
        query_lower = query.lower()
        for rtype, patterns in research_types.items():
            if any(pattern in query_lower for pattern in patterns):
                return rtype
        
        return 'general'
    
    def _get_semantic_embedding(self, query: str) -> List[float]:
        """Get semantic embedding for query"""
        try:
            embedding = self.model.encode(query)
            return embedding.tolist()
        except Exception as e:
            logger.warning(f"Failed to generate semantic embedding: {e}")
            return []
    
    def _fallback_analysis(self, query: str) -> Dict[str, Any]:
        """Fallback analysis if main analysis fails"""
        return {
            'original_query': query,
            'cleaned_query': query.lower(),
            'intent': 'general_research',
            'domains': ['general'],
            'key_concepts': query.split()[:5],
            'temporal_aspect': 'timeless',
            'geographic_scope': 'unspecified',
            'research_type': 'general',
            'semantic_embedding': []
        }
    
    def generate_search_queries(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate multiple search queries based on analysis"""
        base_query = analysis['cleaned_query']
        concepts = analysis['key_concepts']
        intent = analysis['intent']
        domains = analysis['domains']
        
        queries = [base_query]  # Start with original query
        
        # Generate domain-specific variations
        if 'agriculture' in domains:
            queries.extend([
                f"precision agriculture {intent}",
                f"smart farming {intent}",
                f"agricultural technology {intent}",
                f"crop yield optimization {intent}",
                f"farm automation {intent}"
            ])
        
        # Generate concept-based variations
        if concepts:
            for i, concept in enumerate(concepts[:3]):
                queries.append(f"{concept} {intent}")
                queries.append(f"{concept} agriculture")
        
        # Generate intent-specific queries
        if intent == 'trend_analysis':
            queries.extend([
                f"{base_query} recent developments",
                f"{base_query} state of the art",
                f"{base_query} emerging technologies"
            ])
        
        # Remove duplicates and limit
        unique_queries = list(set(queries))[:8]
        logger.info(f"Generated {len(unique_queries)} search queries from analysis")
        
        return unique_queries


if __name__ == "__main__":
    # Test the query analyzer
    analyzer = QueryAnalyzer()
    
    test_queries = [
        "What are the latest developments in AI technology applied to agriculture?",
        "Compare machine learning approaches for crop disease detection",
        "Precision agriculture trends in Europe"
    ]
    
    for query in test_queries:
        print(f"\nAnalyzing: {query}")
        analysis = analyzer.analyze_query(query)
        print(f"Intent: {analysis['intent']}")
        print(f"Domains: {analysis['domains']}")
        print(f"Generated queries: {analyzer.generate_search_queries(analysis)}")
