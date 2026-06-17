import sys
from colorama import Fore, Style, init

init(autoreset=True)

class ClinicalCLI:
    def __init__(self, agent):
        self.agent = agent

    def start(self):
        print(Fore.CYAN + Style.BRIGHT + "\n" + "="*50)
        print(Fore.CYAN + Style.BRIGHT + "  Ayurveda GraphRAG Clinical Orchestrator")
        print(Fore.CYAN + Style.BRIGHT + "="*50)
        print(Fore.YELLOW + "System Initialized. Type 'exit' or 'quit' to stop.")
        print(Fore.YELLOW + "Describe your symptoms to begin the diagnostic process.")

        while True:
            try:
                user_input = input(Fore.GREEN + Style.BRIGHT + "\nPatient > ").strip()
                
                if user_input.lower() in ['exit', 'quit']:
                    print(Fore.RED + "Exiting clinical session...")
                    break
                
                if not user_input:
                    continue

                print(Fore.BLUE + "Orchestrating clinical reasoning...")
                response = self.agent.run(user_input)
                
                print(Fore.MAGENTA + Style.BRIGHT + "\nOrchestrator:")
                print(response)

            except KeyboardInterrupt:
                print(Fore.RED + "\nSession interrupted. Exiting...")
                break
            except Exception as e:
                print(Fore.RED + f"\nAn error occurred: {e}")
                print("Continuing session...")

if __name__ == "__main__":
    # For standalone testing
    from src.pipeline.agent import AyurvedicClinicalAgent
    agent = AyurvedicClinicalAgent()
    try:
        cli = ClinicalCLI(agent)
        cli.start()
    finally:
        agent.close()
