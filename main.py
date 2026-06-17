import os
import argparse
from src.utils.neo4j_client import Neo4jClient
from src.audit.engine import AuditEngine
from src.load.grayu import GrayuLoader
from src.load.bodhi import BodhiLoader
from src.utils.verifier import Verifier

def main():
    parser = argparse.ArgumentParser(description="Ayurveda Knowledge Graph Orchestrator")
    parser.add_argument("--audit", action="store_true", help="Run graph audit")
    parser.add_argument("--load", action="store_true", help="Load data into Neo4j")
    parser.add_argument("--verify", action="store_true", help="Verify loaded data")
    parser.add_argument("--wipe", action="store_true", help="Wipe database before loading")
    parser.add_argument("--cli", action="store_true", help="Launch interactive clinical CLI")
    
    args = parser.parse_args()

    # Default to CLI if no flags provided
    if not (args.audit or args.load or args.verify or args.wipe or args.cli):
        args.cli = True

    # Configuration (could be moved to .env)
    neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    neo4j_user = os.getenv("NEO4J_USER", "neo4j")
    neo4j_password = os.getenv("NEO4J_PASSWORD", "1234")

    if args.cli:
        from src.pipeline.agent import AyurvedicClinicalAgent
        from src.pipeline.cli_app import ClinicalCLI
        agent = AyurvedicClinicalAgent()
        cli = ClinicalCLI(agent)
        try:
            cli.start()
        finally:
            agent.close()
        return

    if args.audit:
        engine = AuditEngine()
        engine.run_all()

    if args.load or args.verify or args.wipe:
        client = Neo4jClient(neo4j_uri, neo4j_user, neo4j_password)
        try:
            if args.wipe:
                client.wipe_database()

            if args.load:
                grayu_loader = GrayuLoader(client)
                grayu_loader.load()
                
                bodhi_loader = BodhiLoader(client)
                bodhi_loader.load_all()

            if args.verify:
                verifier = Verifier(client)
                verifier.verify_counts()
                verifier.run_integrity_checks()
        finally:
            client.close()

if __name__ == "__main__":
    main()
