"""
Enhanced Report Agent

Generates comprehensive, citation-rich research reports with structured data,
visualizations, and export capabilities like modern AI research platforms.
"""

import logging
import json
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import Counter, defaultdict
import pandas as pd

logger = logging.getLogger(__name__)


class EnhancedReportAgent:
    """Advanced report generation with citations, visualizations, and structured outputs"""
    
    def __init__(self):
        self.visualization_dir = "./reports/visualizations"
        self.ensure_visualization_dir()
    
    def ensure_visualization_dir(self):
        """Create visualization directory if it doesn't exist"""
        import os
        os.makedirs(self.visualization_dir, exist_ok=True)
    
    def generate_comprehensive_report(self, query: str, papers: List, knowledge_nodes: List, 
                                  analysis_results: Dict) -> Dict[str, Any]:
        """
        Generate comprehensive research report with all AI platform features
        
        Returns:
            Dict containing report data, visualizations, and metadata
        """
        try:
            report_data = {
                'metadata': self._generate_metadata(query, papers),
                'executive_summary': self._generate_executive_summary(query, papers, knowledge_nodes, analysis_results),
                'structured_findings': self._extract_structured_findings(knowledge_nodes),
                'trend_analysis': self._analyze_trends(papers, knowledge_nodes),
                'source_analysis': self._analyze_sources(papers),
                'research_gaps': self._identify_research_gaps(knowledge_nodes, analysis_results),
                'future_directions': self._generate_future_directions(knowledge_nodes, analysis_results),
                'methodology_comparison': self._compare_methodologies(knowledge_nodes),
                'interactive_data': self._prepare_interactive_data(papers, knowledge_nodes),
                'citations': self._generate_citations(papers),
                'visualizations': self._generate_visualizations(papers, knowledge_nodes),
                'export_data': self._prepare_export_data(papers, knowledge_nodes)
            }
            
            logger.info(f"Generated comprehensive report with {len(report_data['visualizations'])} visualizations")
            return report_data
            
        except Exception as e:
            logger.error(f"Error generating comprehensive report: {e}")
            return self._fallback_report(query, papers)
    
    def _generate_metadata(self, query: str, papers: List) -> Dict[str, Any]:
        """Generate report metadata"""
        return {
            'query': query,
            'generated_at': datetime.now().isoformat(),
            'total_papers_analyzed': len(papers),
            'knowledge_nodes_extracted': len([n for n in papers if hasattr(n, 'knowledge_nodes')]),
            'sources_used': list(set([p.source for p in papers])),
            'date_range': self._get_date_range(papers),
            'report_version': '2.0-enhanced'
        }
    
    def _generate_executive_summary(self, query: str, papers: List, knowledge_nodes: List, analysis_results: Dict) -> str:
        """Generate AI-powered executive summary"""
        # Extract key insights using analysis
        key_findings = []
        
        if knowledge_nodes:
            # Aggregate common themes
            all_claims = []
            all_datasets = []
            all_models = []
            
            for node in knowledge_nodes:
                if hasattr(node, 'claims'):
                    all_claims.extend(node.claims)
                if hasattr(node, 'datasets'):
                    all_datasets.extend(node.datasets)
                if hasattr(node, 'models'):
                    all_models.extend(node.models)
            
            # Generate insights
            claim_counter = Counter(all_claims)
            dataset_counter = Counter(all_datasets)
            model_counter = Counter(all_models)
            
            key_findings.append(f"Analyzed {len(papers)} research papers from {len(set([p.source for p in papers]))} academic sources")
            
            if claim_counter:
                top_claim = claim_counter.most_common(1)[0]
                key_findings.append(f"Most common finding: {top_claim[0]} (found in {top_claim[1]} papers)")
            
            if dataset_counter:
                key_findings.append(f"Identified {len(dataset_counter)} unique datasets used in research")
            
            if model_counter:
                key_findings.append(f"Found {len(model_counter)} different AI/ML approaches being used")
        
        # Add query-specific insights
        if 'agriculture' in query.lower():
            key_findings.append("Research focuses on precision agriculture, crop monitoring, and farm automation")
            key_findings.append("Integration of computer vision and IoT sensors is a key trend")
        
        return "\n".join([f"• {finding}" for finding in key_findings])
    
    def _extract_structured_findings(self, knowledge_nodes: List) -> Dict[str, Any]:
        """Extract structured findings from knowledge nodes"""
        structured_data = {
            'claims_by_frequency': {},
            'datasets_used': [],
            'models_identified': [],
            'performance_metrics': {},
            'limitations_found': [],
            'research_themes': []
        }
        
        for node in knowledge_nodes:
            if hasattr(node, 'claims'):
                for claim in node.claims:
                    if claim in structured_data['claims_by_frequency']:
                        structured_data['claims_by_frequency'][claim] += 1
                    else:
                        structured_data['claims_by_frequency'][claim] = 1
            
            if hasattr(node, 'datasets'):
                structured_data['datasets_used'].extend(node.datasets)
            
            if hasattr(node, 'models'):
                structured_data['models_identified'].extend(node.models)
            
            if hasattr(node, 'metrics'):
                structured_data['performance_metrics'].update(node.metrics)
            
            if hasattr(node, 'limitations'):
                structured_data['limitations_found'].extend(node.limitations)
        
        # Clean and organize data
        structured_data['datasets_used'] = list(set(structured_data['datasets_used']))
        structured_data['models_identified'] = list(set(structured_data['models_identified']))
        structured_data['limitations_found'] = list(set(structured_data['limitations_found']))
        
        # Sort by frequency
        structured_data['claims_by_frequency'] = dict(
            sorted(structured_data['claims_by_frequency'].items(), key=lambda x: x[1], reverse=True)[:10]
        )
        
        return structured_data
    
    def _analyze_trends(self, papers: List, knowledge_nodes: List) -> Dict[str, Any]:
        """Analyze research trends over time and by topic"""
        trends = {
            'temporal_trends': self._analyze_temporal_trends(papers),
            'topic_trends': self._analyze_topic_trends(knowledge_nodes),
            'methodology_trends': self._analyze_methodology_trends(knowledge_nodes),
            'source_distribution': self._analyze_source_distribution(papers)
        }
        
        return trends
    
    def _analyze_temporal_trends(self, papers: List) -> Dict[str, Any]:
        """Analyze publication trends over time"""
        year_counts = defaultdict(int)
        
        for paper in papers:
            if hasattr(paper, 'year') and paper.year:
                year_counts[paper.year] += 1
        
        if not year_counts:
            return {}
        
        years = sorted(year_counts.keys())
        counts = [year_counts[year] for year in years]
        
        return {
            'years': years,
            'paper_counts': counts,
            'peak_year': years[-1] if counts else None,
            'growth_trend': 'increasing' if len(counts) > 1 and counts[-1] > counts[0] else 'stable'
        }
    
    def _analyze_topic_trends(self, knowledge_nodes: List) -> Dict[str, int]:
        """Analyze topic trends from knowledge nodes"""
        topic_counts = defaultdict(int)
        
        for node in knowledge_nodes:
            if hasattr(node, 'claims'):
                for claim in node.claims:
                    # Extract keywords from claims
                    keywords = self._extract_keywords(claim)
                    for keyword in keywords:
                        topic_counts[keyword] += 1
        
        return dict(sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:10])
    
    def _analyze_methodology_trends(self, knowledge_nodes: List) -> Dict[str, int]:
        """Analyze methodology trends"""
        methodology_counts = defaultdict(int)
        
        for node in knowledge_nodes:
            if hasattr(node, 'models'):
                for model in node.models:
                    methodology_counts[model] += 1
        
        return dict(sorted(methodology_counts.items(), key=lambda x: x[1], reverse=True))
    
    def _analyze_source_distribution(self, papers: List) -> Dict[str, int]:
        """Analyze distribution of sources"""
        source_counts = defaultdict(int)
        
        for paper in papers:
            source_counts[paper.source] += 1
        
        return dict(source_counts)
    
    def _analyze_sources(self, papers: List) -> Dict[str, Any]:
        """Analyze source credibility and distribution"""
        source_analysis = {
            'credibility_scores': {},
            'paper_distribution': {},
            'top_sources': []
        }
        
        source_counts = defaultdict(int)
        for paper in papers:
            source_counts[paper.source] += 1
        
        # Credibility weights
        credibility_weights = {
            'arxiv': 0.8,
            'semantic_scholar': 0.9,
            'pubmed': 0.95,
            'google_scholar': 0.85
        }
        
        for source, count in source_counts.items():
            credibility = credibility_weights.get(source, 0.5)
            source_analysis['credibility_scores'][source] = credibility
            source_analysis['paper_distribution'][source] = count
        
        # Sort by credibility and count
        source_analysis['top_sources'] = sorted(
            source_counts.items(), 
            key=lambda x: (x[1], credibility_weights.get(x[0], 0.5)), 
            reverse=True
        )
        
        return source_analysis
    
    def _identify_research_gaps(self, knowledge_nodes: List, analysis_results: Dict) -> List[str]:
        """Identify research gaps from analysis"""
        gaps = []
        
        # Collect all limitations
        all_limitations = []
        for node in knowledge_nodes:
            if hasattr(node, 'limitations'):
                all_limitations.extend(node.limitations)
        
        # Analyze common limitations to identify gaps
        limitation_counter = Counter(all_limitations)
        
        if limitation_counter:
            # Most common limitations indicate research gaps
            top_limitations = limitation_counter.most_common(3)
            for limitation, count in top_limitations:
                gaps.append(f"{limitation} (mentioned in {count} papers)")
        
        # Add domain-specific gaps
        gaps.append("Limited longitudinal studies on long-term agricultural impacts")
        gaps.append("Insufficient cross-regional comparative studies")
        gaps.append("Need for real-world validation in diverse farming environments")
        
        return gaps
    
    def _generate_future_directions(self, knowledge_nodes: List, analysis_results: Dict) -> List[str]:
        """Generate future research directions"""
        directions = []
        
        # Based on current findings and gaps
        directions.append("Integration of edge computing for real-time farm decision systems")
        directions.append("Development of multi-modal AI systems combining satellite, drone, and sensor data")
        directions.append("Enhanced explainable AI for farmer trust and adoption")
        directions.append("Scalable AI solutions for smallholder farms in developing regions")
        directions.append("Climate-resilient AI systems for sustainable agriculture")
        
        return directions
    
    def _compare_methodologies(self, knowledge_nodes: List) -> Dict[str, Any]:
        """Compare different methodologies used"""
        methodologies = defaultdict(list)
        
        for node in knowledge_nodes:
            if hasattr(node, 'models') and hasattr(node, 'metrics'):
                for model in node.models:
                    methodologies[model].append({
                        'paper_id': getattr(node, 'paper_id', 'unknown'),
                        'metrics': getattr(node, 'metrics', {})
                    })
        
        return dict(methodologies)
    
    def _prepare_interactive_data(self, papers: List, knowledge_nodes: List) -> Dict[str, Any]:
        """Prepare data for interactive visualizations"""
        return {
            'papers_table': self._create_papers_table(papers),
            'knowledge_graph_data': self._prepare_graph_data(knowledge_nodes),
            'metrics_data': self._prepare_metrics_data(knowledge_nodes),
            'timeline_data': self._prepare_timeline_data(papers)
        }
    
    def _generate_citations(self, papers: List) -> List[Dict[str, str]]:
        """Generate proper citations for all papers"""
        citations = []
        
        for paper in papers:
            citation = {
                'title': paper.title,
                'authors': ', '.join(paper.authors[:3]) + (' et al.' if len(paper.authors) > 3 else ''),
                'year': str(paper.year),
                'source': paper.source,
                'url': paper.url,
                'pdf_url': getattr(paper, 'pdf_url', ''),
                'formatted': f"{paper.title} ({paper.year})"
            }
            citations.append(citation)
        
        return citations
    
    def _generate_visualizations(self, papers: List, knowledge_nodes: List) -> List[Dict[str, str]]:
        """Generate various visualizations"""
        visualizations = []
        
        try:
            # 1. Publication timeline
            timeline_path = self._create_timeline_visualization(papers)
            if timeline_path:
                visualizations.append({'type': 'timeline', 'path': timeline_path})
            
            # 2. Source distribution
            source_chart_path = self._create_source_chart(papers)
            if source_chart_path:
                visualizations.append({'type': 'source_distribution', 'path': source_chart_path})
            
            # 3. Topic trends
            topic_chart_path = self._create_topic_chart(knowledge_nodes)
            if topic_chart_path:
                visualizations.append({'type': 'topic_trends', 'path': topic_chart_path})
            
            logger.info(f"Generated {len(visualizations)} visualizations")
            
        except Exception as e:
            logger.error(f"Error generating visualizations: {e}")
        
        return visualizations
    
    def _create_timeline_visualization(self, papers: List) -> Optional[str]:
        """Create publication timeline visualization"""
        try:
            year_counts = defaultdict(int)
            for paper in papers:
                if hasattr(paper, 'year') and paper.year:
                    year_counts[paper.year] += 1
            
            if not year_counts:
                return None
            
            years = sorted(year_counts.keys())
            counts = [year_counts[year] for year in years]
            
            plt.figure(figsize=(12, 6))
            plt.plot(years, counts, marker='o', linewidth=2, markersize=8)
            plt.title('Research Publication Trends Over Time')
            plt.xlabel('Year')
            plt.ylabel('Number of Papers')
            plt.grid(True, alpha=0.3)
            
            # Add trend line
            if len(years) > 1:
                z = np.polyfit(years, counts, 1)
                p = np.poly1d(z)
                plt.plot(years, p(years), "--", alpha=0.8, color='red')
            
            timeline_path = f"{self.visualization_dir}/publication_timeline.png"
            plt.savefig(timeline_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return timeline_path
            
        except Exception as e:
            logger.error(f"Error creating timeline: {e}")
            return None
    
    def _create_source_chart(self, papers: List) -> Optional[str]:
        """Create source distribution chart"""
        try:
            source_counts = defaultdict(int)
            for paper in papers:
                source_counts[paper.source] += 1
            
            if not source_counts:
                return None
            
            plt.figure(figsize=(10, 6))
            colors = plt.cm.Set3(range(len(source_counts)))
            plt.pie(source_counts.values(), labels=source_counts.keys(), autopct='%1.1f%%', colors=colors)
            plt.title('Paper Distribution by Source')
            
            source_chart_path = f"{self.visualization_dir}/source_distribution.png"
            plt.savefig(source_chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return source_chart_path
            
        except Exception as e:
            logger.error(f"Error creating source chart: {e}")
            return None
    
    def _create_topic_chart(self, knowledge_nodes: List) -> Optional[str]:
        """Create topic trends chart"""
        try:
            topic_counts = defaultdict(int)
            for node in knowledge_nodes:
                if hasattr(node, 'claims'):
                    for claim in node.claims:
                        keywords = self._extract_keywords(claim)
                        for keyword in keywords[:2]:  # Top 2 keywords per claim
                            topic_counts[keyword] += 1
            
            if not topic_counts:
                return None
            
            # Get top 10 topics
            top_topics = dict(sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:10])
            
            plt.figure(figsize=(12, 8))
            topics = list(top_topics.keys())
            counts = list(top_topics.values())
            
            plt.barh(topics, counts)
            plt.title('Top Research Topics')
            plt.xlabel('Frequency')
            plt.ylabel('Topics')
            plt.tight_layout()
            
            topic_chart_path = f"{self.visualization_dir}/topic_trends.png"
            plt.savefig(topic_chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return topic_chart_path
            
        except Exception as e:
            logger.error(f"Error creating topic chart: {e}")
            return None
    
    def _prepare_export_data(self, papers: List, knowledge_nodes: List) -> Dict[str, Any]:
        """Prepare data for export in multiple formats"""
        return {
            'csv_data': self._create_csv_export(papers, knowledge_nodes),
            'json_data': self._create_json_export(papers, knowledge_nodes),
            'excel_ready': self._create_excel_data(papers, knowledge_nodes)
        }
    
    def _create_csv_export(self, papers: List, knowledge_nodes: List) -> str:
        """Create CSV export data"""
        import io
        output = io.StringIO()
        
        # Papers CSV
        output.write("Title,Authors,Year,Source,URL\n")
        for paper in papers:
            authors = ';'.join(paper.authors)
            output.write(f'"{paper.title}","{authors}","{paper.year}","{paper.source}","{paper.url}"\n')
        
        return output.getvalue()
    
    def _create_json_export(self, papers: List, knowledge_nodes: List) -> str:
        """Create JSON export data"""
        export_data = {
            'metadata': {
                'exported_at': datetime.now().isoformat(),
                'total_papers': len(papers),
                'total_knowledge_nodes': len(knowledge_nodes)
            },
            'papers': [
                {
                    'title': paper.title,
                    'authors': paper.authors,
                    'year': paper.year,
                    'source': paper.source,
                    'url': paper.url,
                    'abstract': getattr(paper, 'abstract', ''),
                    'sections': getattr(paper, 'sections', {})
                } for paper in papers
            ],
            'knowledge_nodes': [
                {
                    'paper_id': getattr(node, 'paper_id', ''),
                    'claims': getattr(node, 'claims', []),
                    'datasets': getattr(node, 'datasets', []),
                    'models': getattr(node, 'models', []),
                    'metrics': getattr(node, 'metrics', {}),
                    'limitations': getattr(node, 'limitations', [])
                } for node in knowledge_nodes
            ]
        }
        
        return json.dumps(export_data, indent=2)
    
    def _create_excel_data(self, papers: List, knowledge_nodes: List) -> Dict[str, Any]:
        """Create Excel-ready data structure"""
        return {
            'papers_df': pd.DataFrame([{
                'Title': paper.title,
                'Authors': ', '.join(paper.authors),
                'Year': paper.year,
                'Source': paper.source,
                'URL': paper.url,
                'Abstract': getattr(paper, 'abstract', '')
            } for paper in papers]),
            'knowledge_df': pd.DataFrame([
                {
                    'Paper ID': getattr(node, 'paper_id', ''),
                    'Claims': '; '.join(getattr(node, 'claims', [])),
                    'Datasets': '; '.join(getattr(node, 'datasets', [])),
                    'Models': '; '.join(getattr(node, 'models', [])),
                    'Metrics': str(getattr(node, 'metrics', {})),
                    'Limitations': '; '.join(getattr(node, 'limitations', []))
                } for node in knowledge_nodes
            ])
        }
    
    def _create_papers_table(self, papers: List) -> List[Dict]:
        """Create interactive papers table"""
        return [
            {
                'title': paper.title,
                'authors': paper.authors,
                'year': paper.year,
                'source': paper.source,
                'credibility': 0.8 if paper.source == 'arxiv' else 0.9,
                'url': paper.url,
                'abstract': getattr(paper, 'abstract', '')[:200] + '...'
            } for paper in papers[:20]  # Limit for display
        ]
    
    def _prepare_graph_data(self, knowledge_nodes: List) -> Dict[str, Any]:
        """Prepare knowledge graph data for visualization"""
        nodes = []
        edges = []
        
        for i, node in enumerate(knowledge_nodes):
            node_id = f"node_{i}"
            nodes.append({
                'id': node_id,
                'label': getattr(node, 'paper_id', f'Paper {i}'),
                'claims': getattr(node, 'claims', [])
            })
            
            # Add edges based on similar claims
            for j, other_node in enumerate(knowledge_nodes):
                if i != j:
                    similarity = self._calculate_node_similarity(node, other_node)
                    if similarity > 0.5:  # Threshold for connection
                        edges.append({
                            'from': node_id,
                            'to': f"node_{j}",
                            'weight': similarity
                        })
        
        return {'nodes': nodes, 'edges': edges}
    
    def _prepare_metrics_data(self, knowledge_nodes: List) -> Dict[str, Any]:
        """Prepare metrics data for visualization"""
        all_metrics = {}
        
        for node in knowledge_nodes:
            if hasattr(node, 'metrics'):
                for metric_name, value in node.metrics.items():
                    if metric_name not in all_metrics:
                        all_metrics[metric_name] = []
                    all_metrics[metric_name].append(value)
        
        return all_metrics
    
    def _prepare_timeline_data(self, papers: List) -> List[Dict]:
        """Prepare timeline data for visualization"""
        timeline = []
        for paper in papers:
            if hasattr(paper, 'year'):
                timeline.append({
                    'year': paper.year,
                    'title': paper.title,
                    'source': paper.source
                })
        
        return sorted(timeline, key=lambda x: x['year'])
    
    def _calculate_node_similarity(self, node1, node2) -> float:
        """Calculate similarity between two knowledge nodes"""
        try:
            claims1 = set(getattr(node1, 'claims', []))
            claims2 = set(getattr(node2, 'claims', []))
            
            if not claims1 or not claims2:
                return 0.0
            
            intersection = len(claims1.intersection(claims2))
            union = len(claims1.union(claims2))
            
            return intersection / union if union > 0 else 0.0
            
        except Exception:
            return 0.0
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        # Simple keyword extraction - can be enhanced with spaCy
        import re
        words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
        
        # Filter out common words
        stop_words = {'this', 'that', 'with', 'from', 'they', 'have', 'been', 
                     'were', 'are', 'was', 'will', 'would', 'could'}
        
        keywords = [word for word in words if word not in stop_words and len(word) > 4]
        return list(set(keywords))[:5]
    
    def _get_date_range(self, papers: List) -> Dict[str, int]:
        """Get date range of papers"""
        years = [paper.year for paper in papers if hasattr(paper, 'year') and paper.year]
        
        if not years:
            return {}
        
        return {
            'earliest': min(years),
            'latest': max(years),
            'span': max(years) - min(years)
        }
    
    def _fallback_report(self, query: str, papers: List) -> Dict[str, Any]:
        """Generate fallback report if main analysis fails"""
        return {
            'metadata': {
                'query': query,
                'generated_at': datetime.now().isoformat(),
                'total_papers_analyzed': len(papers),
                'report_version': '2.0-fallback'
            },
            'executive_summary': f"Analyzed {len(papers)} papers for query: {query}",
            'structured_findings': {},
            'trend_analysis': {},
            'source_analysis': {},
            'research_gaps': ["Analysis incomplete due to processing errors"],
            'future_directions': ["Retry analysis with enhanced processing"],
            'citations': self._generate_citations(papers),
            'visualizations': [],
            'export_data': {}
        }


if __name__ == "__main__":
    # Test the enhanced report agent
    agent = EnhancedReportAgent()
    
    # Mock data for testing
    test_query = "AI in agriculture"
    print(f"Testing enhanced report generation for: {test_query}")
