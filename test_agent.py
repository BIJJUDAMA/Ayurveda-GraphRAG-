import os
from src.pipeline.agent import AyurvedicClinicalAgent

def test_agent():
    agent = AyurvedicClinicalAgent()
    try:
        response = agent.run("I have severe fever and headache")
        print("\n--- AGENT RESPONSE ---")
        print(response)
        print("----------------------")
    finally:
        agent.close()

if __name__ == "__main__":
    test_agent()
