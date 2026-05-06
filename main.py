import argparse
import logging
import sys
import json
from pathlib import Path
from pipelines.router import Router
from memory.session_memory import SessionMemory
from tools.config_loader import load_settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('research_platform.log')
    ]
)

logger = logging.getLogger(__name__)


def interactive_mode():
    """Interactive mode for user input"""
    print("=" * 60)
    print(" AI Research Platform - Interactive Mode")
    print("=" * 60)
    print("\nAvailable modes:")
    print("1. literature - Literature review and synthesis")
    print("2. datascience - Literature review + ML experiments")
    print("\n")
    
    while True:
        try:
            # Get research topic
            topic = input(" Enter your research topic (or 'quit' to exit): ").strip()
            
            if topic.lower() in ['quit', 'exit', 'q']:
                print(" Goodbye!")
                break
            
            if not topic:
                print(" Please enter a valid research topic.")
                continue
            
            # Get mode
            mode_input = input(" Select mode [literature/datascience] (default: literature): ").strip()
            mode = mode_input.lower() if mode_input else 'literature'
            
            if mode not in ['literature', 'datascience']:
                print(" Invalid mode. Using 'literature' as default.")
                mode = 'literature'
            
            print(f"\n Starting research on: '{topic}' using {mode} mode...")
            print("-" * 60)
            
            # Run research
            success = run_research(topic, mode)
            
            if success:
                print(f"\n Research completed successfully!")
                print(f" Reports saved in: {load_settings()['paths']['reports_dir']}")
            else:
                print(f"\n Research encountered errors. Check logs for details.")
            
            print("\n" + "=" * 60)
            
        except KeyboardInterrupt:
            print("\n Research interrupted. Goodbye!")
            break
        except Exception as e:
            logger.error(f"Error in interactive mode: {str(e)}")
            print(f" An error occurred: {str(e)}")


def run_research(topic, mode):
    """Run research pipeline with proper error handling"""
    try:
        # Initialize components
        memory = SessionMemory()
        router = Router(memory)
        
        # Get pipeline
        pipeline = router.route(mode)
        
        # Create research plan
        from agents.planner_agent import PlannerAgent
        planner = PlannerAgent()
        plan = planner.run(topic)
        
        # Run pipeline
        report = pipeline.run(plan)
        
        # Handle enhanced report format
        if isinstance(report, dict) and 'enhanced_report' in report:
            # Enhanced AI research platform report
            enhanced_report = report['enhanced_report']
            generate_enhanced_report(enhanced_report, topic)
            
            # Generate visualizations
            if report.get('visualizations'):
                generate_visualization_files(report['visualizations'])
            
            # Generate export files
            if report.get('export_data'):
                generate_export_files(report['export_data'], topic)
            
            # Also generate traditional PDF for compatibility
            if hasattr(report, 'traditional_report'):
                generate_pdf_report(report['traditional_report'])
        else:
            # Traditional report format for compatibility
            generate_pdf_report(report)
        
        return True
        
    except ConnectionError as e:
        logger.error(f"Error running research: {str(e)}")
        print(f"\n ❌ Connection Error")
        print(f" {str(e)}")
        return False
    
    except TimeoutError as e:
        logger.error(f"Error running research: {str(e)}")
        print(f"\n ❌ Timeout Error: {str(e)}")
        print(f" The LLM took too long to respond. Try again or check if the model is loaded.")
        return False
    
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Error running research: {str(e)}")
        print(f"\n ❌ Invalid Response: {str(e)}")
        print(f" The LLM returned an unexpected format. Check the model and try again.")
        return False
    
    except Exception as e:
        logger.error(f"Error running research: {str(e)}")
        print(f"\n ❌ Error: {str(e)}")
        return False


def generate_enhanced_report(enhanced_report, topic):
    """Generate enhanced AI research platform report"""
    try:
        from pathlib import Path
        from slugify import slugify
        from datetime import datetime
        import markdown2
        
        # Create comprehensive markdown content
        metadata = enhanced_report.get('metadata', {})
        exec_summary = enhanced_report.get('executive_summary', 'No executive summary available')
        findings = enhanced_report.get('structured_findings', {})
        trends = enhanced_report.get('trend_analysis', {})
        source_analysis = enhanced_report.get('source_analysis', {})
        gaps = enhanced_report.get('research_gaps', [])
        directions = enhanced_report.get('future_directions', [])
        citations = enhanced_report.get('citations', [])
        
        md_content = f"""
# Enhanced AI Research Platform Report

## Query Analysis
**Original Query:** {topic}
**Total Papers Analyzed:** {metadata.get('total_papers_analyzed', 0)}
**Sources Used:** {', '.join(metadata.get('sources_used', []))}
**Date Range:** {metadata.get('date_range', {}).get('earliest', 'N/A')} - {metadata.get('date_range', {}).get('latest', 'N/A')}
**Report Version:** {metadata.get('report_version', '2.0')}

## Executive Summary
{exec_summary}

## Key Research Findings

### Most Common Claims
{chr(10).join(f"- {claim} ({count} papers)" for claim, count in findings.get('claims_by_frequency', {}).items())}

### Datasets Used
{chr(10).join(f"- {dataset}" for dataset in findings.get('datasets_used', []))}

### AI/ML Models Identified
{chr(10).join(f"- {model}" for model in findings.get('models_identified', []))}

### Performance Metrics
{chr(10).join(f"- {metric}: {value}" for metric, value in findings.get('performance_metrics', {}).items())}

## Research Trend Analysis

### Publication Timeline
**Peak Year:** {trends.get('temporal_trends', {}).get('peak_year', 'N/A')}
**Growth Trend:** {trends.get('temporal_trends', {}).get('growth_trend', 'stable')}

### Top Research Topics
{chr(10).join(f"- {topic} ({count} mentions)" for topic, count in trends.get('topic_trends', {}).items())}

### Source Credibility Analysis
{chr(10).join(f"- {source}: {credibility_score:.2f} (weight: {weight:.2f})" for source, credibility_score, weight in source_analysis.get('credibility_scores', {}).items())}

## Research Gaps Identified
{chr(10).join(f"- {gap}" for gap in gaps)}

## Future Research Directions
{chr(10).join(f"- {direction}" for direction in directions)}

## Complete Citations
{chr(10).join(f"[{i+1}. {citation['title']} ({citation['year']}) - {citation['authors']}]({citation['source']})" for i, citation in enumerate(citations[:20]))}

## Methodology Comparison
{chr(10).join(f"- {method}: Used in {len(papers)} papers" for method, papers in enhanced_report.get('methodology_comparison', {}).items())}

---

*Report generated by AI Research Platform v2.0 with semantic understanding and multi-database analysis*
"""
        
        # Save enhanced markdown report
        settings = load_settings()
        reports_dir = Path(settings["paths"]["reports_dir"])
        reports_dir.mkdir(exist_ok=True)
        
        topic_slug = slugify(topic)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save enhanced markdown
        md_file = reports_dir / f"{topic_slug}_enhanced_{timestamp}.md"
        md_file.write_text(md_content, encoding='utf-8')
        
        # Save traditional PDF for compatibility
        from tools.pdf_report import markdown_to_pdf
        pdf_file = reports_dir / f"{topic_slug}_enhanced_{timestamp}.pdf"
        markdown_to_pdf(md_content, str(pdf_file))
        
        logger.info(f"Enhanced reports saved: {md_file} and {pdf_file}")
        
    except Exception as e:
        logger.error(f"Error generating enhanced report: {e}")


def generate_visualization_files(visualizations):
    """Generate and save visualization files"""
    try:
        from pathlib import Path
        import shutil
        
        viz_dir = Path("./reports/visualizations")
        viz_dir.mkdir(exist_ok=True)
        
        for viz in visualizations:
            if viz.get('path') and Path(viz['path']).exists():
                # Copy visualization to reports directory
                viz_path = Path(viz['path'])
                dest_path = viz_dir / f"{viz['type']}.png"
                shutil.copy2(viz_path, dest_path)
                logger.info(f"Copied {viz['type']} visualization to {dest_path}")
        
    except Exception as e:
        logger.error(f"Error generating visualization files: {e}")


def generate_export_files(export_data, topic):
    """Generate export files in multiple formats"""
    try:
        from pathlib import Path
        from slugify import slugify
        from datetime import datetime
        
        settings = load_settings()
        reports_dir = Path(settings["paths"]["reports_dir"])
        reports_dir.mkdir(exist_ok=True)
        
        topic_slug = slugify(topic)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save CSV export
        if export_data.get('csv_data'):
            csv_file = reports_dir / f"{topic_slug}_data_{timestamp}.csv"
            csv_file.write_text(export_data['csv_data'], encoding='utf-8')
            logger.info(f"CSV data saved: {csv_file}")
        
        # Save JSON export
        if export_data.get('json_data'):
            json_file = reports_dir / f"{topic_slug}_data_{timestamp}.json"
            json_file.write_text(export_data['json_data'], encoding='utf-8')
            logger.info(f"JSON data saved: {json_file}")
        
        # Save Excel-ready data (as CSV for now)
        if export_data.get('excel_ready'):
            excel_df = export_data['excel_ready'].get('papers_df')
            if excel_df is not None:
                excel_file = reports_dir / f"{topic_slug}_papers_{timestamp}.csv"
                excel_df.to_csv(excel_file, index=False, encoding='utf-8')
                logger.info(f"Excel-ready data saved: {excel_file}")
        
    except Exception as e:
        logger.error(f"Error generating export files: {e}")


def generate_pdf_report(report):
    """Generate PDF report from research results"""
    try:
        from tools.pdf_report import markdown_to_pdf
        from slugify import slugify
        from datetime import datetime
        import markdown2
        
        # Create markdown content
        md_content = f"""
# Research Report

**Topic:** {report.query}

## Summary
{getattr(report, 'summary', 'No summary available')}

## Key Findings
{chr(10).join(f"- {finding}" for finding in getattr(report, 'key_findings', []))}

## Research Gaps
{chr(10).join(f"- {gap}" for gap in getattr(report, 'research_gaps', []))}

## Future Directions
{chr(10).join(f"- {direction}" for direction in getattr(report, 'future_directions', []))}

## Sources
{chr(10).join(f"- {source}" for source in getattr(report, 'sources', []))}
"""
        
        # Save files
        settings = load_settings()
        reports_dir = Path(settings["paths"]["reports_dir"])
        reports_dir.mkdir(exist_ok=True)
        
        # Generate filename
        topic_slug = slugify(report.query)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save markdown
        md_file = reports_dir / f"{topic_slug}_{timestamp}.md"
        md_file.write_text(md_content, encoding='utf-8')
        
        # Save PDF
        pdf_file = reports_dir / f"{topic_slug}_{timestamp}.pdf"
        markdown_to_pdf(md_content, str(pdf_file))
        
        logger.info(f"Reports saved: {md_file} and {pdf_file}")
        
    except Exception as e:
        logger.error(f"Error generating PDF report: {str(e)}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="AI Research Platform - Autonomous research automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --topic "Graph Neural Networks for Drug Discovery"
  python main.py --topic "AI agents for autonomous software development" --mode datascience
  python main.py --interactive  # For interactive mode
        """
    )
    
    parser.add_argument("--topic", type=str, help="Research topic")
    parser.add_argument("--mode", type=str, default="literature", 
                       choices=["literature", "datascience"],
                       help="Research mode: literature or datascience")
    parser.add_argument("--interactive", action="store_true", 
                       help="Run in interactive mode")
    
    args = parser.parse_args()
    
    try:
        if args.interactive or not args.topic:
            # Interactive mode
            interactive_mode()
        else:
            # Command line mode
            logger.info(f"Starting research on topic: {args.topic}")
            logger.info(f"Using mode: {args.mode}")
            
            success = run_research(args.topic, args.mode)
            
            if success:
                print("\n Research completed successfully!")
                print(f" Reports saved in: {load_settings()['paths']['reports_dir']}")
            else:
                print("\n Research failed. Check logs for details.")
                sys.exit(1)
                
    except KeyboardInterrupt:
        print("\n Research interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        print(f" Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()