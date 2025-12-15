#!/usr/bin/env python3
"""
Ticket Classifier Script
Classifies customer support tickets using OpenAI's API.
"""

import json
import os
import sys
from typing import Dict, List, Any
from openai import OpenAI
from openai import APIError, RateLimitError, APIConnectionError
from dotenv import load_dotenv


# Category definitions
CATEGORIES = {
    "CANCEL_REFUND": "Customer wants to cancel AND get a refund",
    "CANCEL_ONLY": "Customer wants to cancel, no refund requested",
    "PRORATED_REFUND": "Customer wants to switch from annual to monthly billing",
    "PLATFORM_REDIRECT": "Customer subscribed via iOS/Android app store",
    "ESCALATE": "Unclear intent, edge case, or requires human judgment"
}


def load_tickets(file_path: str) -> Dict[str, Any]:
    """Load tickets from JSON file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in '{file_path}': {e}")
        sys.exit(1)


def classify_ticket(client: OpenAI, ticket: Dict[str, str], categories: Dict[str, str]) -> str:
    """
    Classify a single ticket using OpenAI API.
    
    Args:
        client: OpenAI client instance
        ticket: Ticket dictionary with 'id', 'subject', 'body'
        categories: Dictionary of category descriptions
        
    Returns:
        Predicted category name
    """
    # Build category descriptions for the prompt
    category_descriptions = "\n".join([
        f"- {cat}: {desc}" for cat, desc in categories.items()
    ])
    
    prompt = f"""You are a customer support ticket classifier. Classify the following ticket into exactly one of these categories:

{category_descriptions}

Ticket Subject: {ticket['subject']}
Ticket Body: {ticket['body']}

Respond with ONLY the category name (e.g., CANCEL_REFUND, CANCEL_ONLY, PRORATED_REFUND, PLATFORM_REDIRECT, or ESCALATE). Do not include any explanation or additional text."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Using a cost-effective model
            messages=[
                {"role": "system", "content": "You are a precise ticket classification assistant. Always respond with only the category name."},
                {"role": "user", "content": prompt}
            ],
            temperature=0,  # Low temperature for consistent classification
            max_tokens=20
        )
        
        predicted = response.choices[0].message.content.strip().upper()
        
        # Validate the response is one of the expected categories
        if predicted not in categories:
            print(f"Warning: Ticket {ticket['id']} got unexpected category '{predicted}', defaulting to ESCALATE")
            return "ESCALATE"
        
        return predicted
        
    except RateLimitError:
        print(f"Error: Rate limit exceeded for ticket {ticket['id']}")
        return "ESCALATE"
    except APIConnectionError:
        print(f"Error: Connection error for ticket {ticket['id']}")
        return "ESCALATE"
    except APIError as e:
        print(f"Error: API error for ticket {ticket['id']}: {e}")
        return "ESCALATE"
    except Exception as e:
        print(f"Error: Unexpected error for ticket {ticket['id']}: {e}")
        return "ESCALATE"


def main():
    """Main function to classify tickets and generate results."""
    # Load environment variables from .env file
    load_dotenv()
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable not set.")
        print("Please set it using: export OPENAI_API_KEY='your-key-here'")
        sys.exit(1)
    
    # Initialize OpenAI client
    client = OpenAI(api_key=api_key)
    
    # Load tickets
    print("Loading tickets from tickets.json...")
    data = load_tickets("tickets.json")
    tickets = data.get("tickets", [])
    
    if not tickets:
        print("Error: No tickets found in tickets.json")
        sys.exit(1)
    
    print(f"Found {len(tickets)} tickets to classify.\n")
    
    # Get categories from metadata if available, otherwise use default
    categories = data.get("metadata", {}).get("categories", CATEGORIES)
    
    # Classify each ticket
    results = []
    for i, ticket in enumerate(tickets, 1):
        print(f"Classifying ticket {i}/{len(tickets)}: {ticket['id']}...", end=" ")
        
        predicted = classify_ticket(client, ticket, categories)
        expected = ticket.get("expected_classification", "")
        is_correct = predicted == expected
        
        result = {
            "ticket_id": ticket["id"],
            "predicted_classification": predicted,
            "expected_classification": expected,
            "is_correct": is_correct
        }
        results.append(result)
        
        status = "✓" if is_correct else "✗"
        print(f"{status} (Predicted: {predicted}, Expected: {expected})")
    
    # Write results to JSON file
    output_file = "results.json"
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\nResults written to {output_file}")
    except Exception as e:
        print(f"\nError writing results: {e}")
        sys.exit(1)
    
    # Print summary
    correct = sum(1 for r in results if r["is_correct"])
    accuracy = (correct / len(results)) * 100 if results else 0
    print(f"\nSummary:")
    print(f"  Total tickets: {len(results)}")
    print(f"  Correct: {correct}")
    print(f"  Incorrect: {len(results) - correct}")
    print(f"  Accuracy: {accuracy:.1f}%")


if __name__ == "__main__":
    main()

