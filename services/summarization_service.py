import google.generativeai as genai
import os
import json
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class SummarizationService:
    """Service for generating summaries using Google Gemini"""
    
    def __init__(self):
        """Initialize the summarization service"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here":
            raise ValueError("Gemini API key not found. Please set GEMINI_API_KEY in your .env file")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("SummarizationService initialized successfully")
    
    def generate_summary(self, transcript: str, detailed: bool = True, extract_participants: bool = True) -> Dict:
        """
        Generate comprehensive summary with action items from meeting transcript
        
        Args:
            transcript: The meeting transcript text
            detailed: Whether to generate a detailed summary
            extract_participants: Whether to extract participant names
        
        Returns:
            Dictionary containing summary, key decisions, action items, and participants
        """
        try:
            prompt = self._create_summary_prompt(transcript, detailed, extract_participants)
            
            response = self.model.generate_content(prompt)
            
            # Parse the structured response
            result = self._parse_summary_response(response.text)
            
            logger.info("Successfully generated meeting summary")
            return result
            
        except Exception as e:
            logger.error(f"Summary generation failed: {str(e)}")
            raise Exception(f"Summary generation failed: {str(e)}")
    
    def _create_summary_prompt(self, transcript: str, detailed: bool, extract_participants: bool) -> str:
        """Create a detailed prompt for meeting summarization"""
        
        participant_instruction = """
            "participants": ["List of participants mentioned by name in the conversation"],""" if extract_participants else """
            "participants": [],"""
        
        detail_instruction = "a comprehensive and detailed summary" if detailed else "a concise summary"
        
        return f"""
        Summarize this meeting transcript into key decisions and action items.

        Meeting Transcript:
        {transcript}

        Please provide your analysis in the following JSON structure:
        {{
            "summary": "Provide {detail_instruction} of the main discussion points, decisions made, and outcomes",
            "key_decisions": ["Decision 1", "Decision 2", "Decision 3", "..."],
            "action_items": [
                {{
                    "task": "Clear description of what needs to be done",
                    "assignee": "Person responsible (if mentioned, otherwise null)",
                    "deadline": "Deadline or timeframe (if mentioned, otherwise null)",
                    "priority": "high/medium/low (based on urgency indicated)"
                }},
                "... more action items"
            ],{participant_instruction}
            "topics_discussed": ["Main topic 1", "Main topic 2", "..."],
            "meeting_type": "Type of meeting (e.g., 'team standup', 'project review', 'brainstorming', etc.)",
            "next_meeting": "Information about next meeting if mentioned, otherwise null"
        }}

        Instructions:
        1. Extract only information explicitly mentioned in the transcript
        2. Be specific and actionable with action items
        3. Identify clear decisions that were made during the meeting
        4. Note who is responsible for each action item when mentioned
        5. Prioritize action items based on urgency/importance indicated in the discussion
        6. Include all participants who spoke or were mentioned by name
        7. Identify the main topics that were discussed
        8. Determine the type/purpose of the meeting
        9. Note any information about follow-up meetings
        
        Important: Respond only with valid JSON, no additional text or markdown formatting.
        """
    
    def _parse_summary_response(self, response_text: str) -> Dict:
        """Parse and validate the Gemini response"""
        try:
            # Clean the response text to extract JSON
            response_text = response_text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            elif response_text.startswith("```"):
                response_text = response_text[3:]
                
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            # Parse JSON
            result = json.loads(response_text)
            
            # Validate and clean action items
            cleaned_action_items = []
            for item in result.get("action_items", []):
                if isinstance(item, dict):
                    cleaned_action_items.append({
                        "task": item.get("task", ""),
                        "assignee": item.get("assignee"),
                        "deadline": item.get("deadline"),
                        "priority": item.get("priority", "medium")
                    })
                elif isinstance(item, str):
                    cleaned_action_items.append({
                        "task": item,
                        "assignee": None,
                        "deadline": None,
                        "priority": "medium"
                    })
            
            # Validate required fields and provide defaults
            validated_result = {
                "summary": result.get("summary", "Summary not available"),
                "key_decisions": result.get("key_decisions", []),
                "action_items": cleaned_action_items,
                "participants": result.get("participants", []),
                "topics_discussed": result.get("topics_discussed", []),
                "meeting_type": result.get("meeting_type", "General meeting"),
                "next_meeting": result.get("next_meeting")
            }
            
            return validated_result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {str(e)}")
            logger.error(f"Response text: {response_text[:500]}...")
            # Fallback: create a basic summary
            return self._create_fallback_summary(response_text)
        except Exception as e:
            logger.error(f"Error parsing summary response: {str(e)}")
            raise
    
    def _create_fallback_summary(self, text: str) -> Dict:
        """Create a fallback summary if JSON parsing fails"""
        return {
            "summary": text[:1000] + "..." if len(text) > 1000 else text,
            "key_decisions": [],
            "action_items": [],
            "participants": [],
            "topics_discussed": [],
            "meeting_type": "General meeting",
            "next_meeting": None
        }
    
    def generate_action_items_only(self, transcript: str) -> List[Dict]:
        """
        Generate only action items from transcript
        
        Args:
            transcript: The meeting transcript text
        
        Returns:
            List of action items
        """
        try:
            prompt = f"""
            Extract action items from this meeting transcript. Return as JSON array:
            
            {transcript}
            
            Format:
            [
                {{
                    "task": "What needs to be done",
                    "assignee": "Who is responsible (or null if not mentioned)",
                    "deadline": "When it's due (or null if not mentioned)",
                    "priority": "high/medium/low"
                }},
                ... more items
            ]
            
            Only include clear, actionable items mentioned in the transcript.
            Respond with valid JSON only, no additional text.
            """
            
            response = self.model.generate_content(prompt)
            
            # Parse action items
            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            elif response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            action_items = json.loads(response_text)
            
            return action_items
            
        except Exception as e:
            logger.error(f"Action items generation failed: {str(e)}")
            return []
    
    def generate_key_decisions_only(self, transcript: str) -> List[str]:
        """
        Generate only key decisions from transcript
        
        Args:
            transcript: The meeting transcript text
        
        Returns:
            List of key decisions
        """
        try:
            prompt = f"""
            Extract key decisions from this meeting transcript. Return as JSON array of strings:
            
            {transcript}
            
            Format:
            ["Decision 1", "Decision 2", "Decision 3"]
            
            Only include clear decisions that were made during the meeting.
            Respond with valid JSON only, no additional text.
            """
            
            response = self.model.generate_content(prompt)
            
            # Parse decisions
            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            elif response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            decisions = json.loads(response_text)
            
            return decisions if isinstance(decisions, list) else []
            
        except Exception as e:
            logger.error(f"Key decisions generation failed: {str(e)}")
            return []
