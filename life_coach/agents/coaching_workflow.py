"""LangGraph workflow engine for Zoe AI Life Coach."""
from typing import Annotated, Any, Dict, List, TypedDict, Optional
import operator

from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from ..config.settings import settings


class CoachingState(TypedDict):
    """State for the coaching workflow."""
    user_id: str
    message: str
    intent: str
    context: Dict[str, Any]
    response: str
    actions: Annotated[List[Dict[str, Any]], operator.add]


# Initialize LLM
llm = ChatOpenAI(
    model="gpt-4-turbo-preview",
    temperature=0.7,
    api_key=settings.openai_api_key
)


def classify_user_intent(state: CoachingState) -> CoachingState:
    """Classify the user's intent from their message."""
    prompt = ChatPromptTemplate.from_template("""
    You are Zoe AI, a top-level Life Coach. Analyze the user's message and classify their intent.
    
    Return a JSON with:
    - intent: One of ["goal_setting", "progress_check", "motivation", "reminder", "planning", "research", "general"]
    - confidence: Float between 0-1
    - context: Any relevant context extracted
    - language: "hindi" or "english" based on user preference

    User message: {message}
    Previous context: {context}
    
    Guidelines:
    - Be smart about understanding mixed Hindi-English
    - Detect if user wants goal setting, motivation, planning, reminders
    - Extract key entities like goals, timelines, preferences
    """)

    chain = prompt | llm | JsonOutputParser()
    result = chain.invoke({
        "message": state["message"],
        "context": state.get("context", {})
    })

    return {
        **state,
        "intent": result.get("intent", "general"),
        "context": {**state.get("context", {}), **result.get("context", {})}
    }


def goal_planning_agent(state: CoachingState) -> CoachingState:
    """Handle goal setting and planning requests using enhanced algorithms."""
    try:
        # For now, use basic goal planning since async is not
        # directly supported in LangGraph node functions.
        # The enhanced planner can be called from the main processing function.
        prompt = ChatPromptTemplate.from_template("""
        You are Zoe, an AI life coach. Help the user set and plan their goals
        using SMART methodology.

        User message: {message}
        User context: {context}

        Create a SMART goal (Specific, Measurable, Achievable, Relevant,
        Time-bound) and break it down into actionable milestones.

        Provide:
        1. SMART goal formulation
        2. Success probability estimate
        3. Timeline with milestones
        4. Required resources
        5. Potential obstacles and solutions
        6. Motivation and accountability measures

        Keep your response supportive and actionable.
        """)

        response = llm.invoke(prompt.format(
            message=state["message"],
            context=state.get("context", {})
        )).content

        # Add action to create/update goals
        actions = state.get("actions", [])
        actions.append({
            "type": "create_enhanced_goal_plan",
            "user_id": state["user_id"],
            "message": state["message"],
            "context": state.get("context", {})
        })

        return {
            **state,
            "response": response,
            "actions": actions
        }

    except Exception:
        # Fallback to basic goal planning if enhanced planning fails
        prompt = ChatPromptTemplate.from_template("""
        You are Zoe, an AI life coach. Help the user set and plan their goals.

        User message: {message}
        User context: {context}

        Provide:
        1. A personalized goal plan
        2. Specific, actionable steps
        3. Timeline suggestions
        4. Motivation and encouragement

        Keep your response supportive and actionable.
        """)

        response = llm.invoke(prompt.format(
            message=state["message"],
            context=state.get("context", {})
        )).content

        # Add action to create/update goals
        actions = state.get("actions", [])
        actions.append({
            "type": "create_goal_plan",
            "user_id": state["user_id"],
            "goals": [],  # Will be extracted from response
            "preferences": state.get("context", {})
        })

        return {
            **state,
            "response": response,
            "actions": actions
        }


def accountability_agent(state: CoachingState) -> CoachingState:
    """Handle progress checking and accountability with enhanced analytics."""
    # For LangGraph compatibility, we prepare the request for async processing
    # The actual enhanced accountability logic will be
    # handled in the main processor

    # Add action to trigger enhanced progress analysis
    actions = state.get("actions", [])
    actions.append({
        "type": "enhanced_progress_analysis",
        "user_id": state["user_id"],
        "message": state["message"],
        "context": state.get("context", {})
    })

    # Provide a basic response that will be enhanced by the main processor
    basic_response = """
    I'm analyzing your progress with detailed metrics and insights.
    I'll provide you with comprehensive progress tracking, trend analysis,
    and personalized recommendations to help you stay on track with your goals.
    """

    return {
        **state,
        "response": basic_response.strip(),
        "actions": actions
    }


def motivation_agent(state: CoachingState) -> CoachingState:
    """Provide motivational coaching and support."""
    prompt = ChatPromptTemplate.from_template("""
    You are Zoe, an AI life coach. Provide motivation and emotional support.

    User message: {message}
    User context: {context}

    Provide:
    1. Empathetic understanding
    2. Motivational encouragement
    3. Positive reframing
    4. Practical advice
    5. Inspirational message

    Be warm, supportive, and uplifting.
    """)

    response = llm.invoke(prompt.format(
        message=state["message"],
        context=state.get("context", {})
    ))

    return {
        **state,
        "response": response.content,
        "actions": state.get("actions", [])
    }


def reminder_agent(state: CoachingState) -> CoachingState:
    """Handle reminder setup and scheduling."""
    prompt = ChatPromptTemplate.from_template("""
    You are Zoe, an AI life coach. Help set up reminders and schedules.

    User message: {message}
    User context: {context}

    Provide:
    1. Reminder suggestions
    2. Scheduling recommendations
    3. Time management tips
    4. Confirmation of reminder setup

    Be helpful and organized.
    """)

    response = llm.invoke(prompt.format(
        message=state["message"],
        context=state.get("context", {})
    ))

    # Add action to create reminders
    actions = state.get("actions", [])
    actions.append({
        "type": "create_reminder",
        "user_id": state["user_id"],
        "reminder_type": "custom",
        "message": "Custom reminder"  # Will be extracted from response
    })

    return {
        **state,
        "response": response.content,
        "actions": actions
    }


def response_generator(state: CoachingState) -> CoachingState:
    """Generate the final response with beautiful formatting and no ** markdown."""
    response = state.get("response", "मैं आपकी journey में help करने के लिए यहाँ हूँ!")
    intent = state.get("intent", "general")
    
    # Format response beautifully without ** markdown
    if "goal" in response.lower() or intent == "goal_setting":
        formatted_response = f"🎯 {response}"
    elif "motivat" in response.lower() or intent == "motivation":
        formatted_response = f"💪 {response}"
    elif "remind" in response.lower() or intent == "reminder":
        formatted_response = f"⏰ {response}"
    elif "plan" in response.lower() or intent == "planning":
        formatted_response = f"📋 {response}"
    else:
        formatted_response = f"💫 {response}"
    
    # Remove any ** markdown and replace with proper formatting
    formatted_response = formatted_response.replace("**", "")
    formatted_response = formatted_response.replace("*", "")
    
    # Add encouraging closing
    if not any(ending in formatted_response.lower() for ending in ["!", "?", "।"]):
        formatted_response += " 😊"

    return {
        **state,
        "response": formatted_response
    }


def route_to_agent(state: CoachingState) -> str:
    """Route to the appropriate agent based on intent."""
    intent = state.get("intent", "general")

    routing_map = {
        "goal_setting": "goal_planning",
        "progress_check": "accountability",
        "motivation": "motivation",
        "reminder": "reminder_setup"
    }

    return routing_map.get(intent, "motivation")  # Default to motivation


def create_coaching_workflow() -> StateGraph:
    """Create and configure the coaching workflow."""
    workflow = StateGraph(CoachingState)

    # Add nodes
    workflow.add_node("classify_intent", classify_user_intent)
    workflow.add_node("goal_planning", goal_planning_agent)
    workflow.add_node("accountability", accountability_agent)
    workflow.add_node("motivation", motivation_agent)
    workflow.add_node("reminder_setup", reminder_agent)
    workflow.add_node("generate_response", response_generator)

    # Add edges with conditional routing
    workflow.add_edge(START, "classify_intent")
    workflow.add_conditional_edges(
        "classify_intent",
        route_to_agent,
        {
            "goal_planning": "goal_planning",
            "accountability": "accountability",
            "motivation": "motivation",
            "reminder_setup": "reminder_setup"
        }
    )

    # All agents route to response generation
    agents = [
        "goal_planning", "accountability", "motivation", "reminder_setup"
    ]
    for agent in agents:
        workflow.add_edge(agent, "generate_response")

    workflow.add_edge("generate_response", END)

    return workflow.compile()


# Global workflow instance
coaching_workflow = create_coaching_workflow()


def process_user_message(
    user_id: str,
    message: str,
    context: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Process a user message through the coaching workflow."""
    if context is None:
        context = {}

    # Simple intent classification based on message content
    message_lower = message.lower()
    intent = "general"

    if any(word in message_lower for word in ["goal", "want to", "achieve", "target"]):
        intent = "goal_setting"
    elif any(word in message_lower for word in ["progress", "how am i", "doing", "status"]):
        intent = "progress_check"
    elif any(word in message_lower for word in ["motivation", "motivate", "inspire", "encourage"]):
        intent = "motivation"
    elif any(word in message_lower for word in ["remind", "reminder", "schedule", "notify"]):
        intent = "reminder"

    # Generate appropriate actions based on intent
    actions = []
    if intent == "goal_setting":
        actions.append({
            "type": "create_enhanced_goal_plan",
            "user_id": user_id,
            "message": message,
            "context": context
        })
    elif intent == "progress_check":
        actions.append({
            "type": "enhanced_progress_analysis",
            "user_id": user_id,
            "message": message,
            "context": context
        })
    elif intent == "reminder":
        actions.append({
            "type": "create_reminder",
            "user_id": user_id,
            "reminder_type": "custom",
            "message": "Custom reminder"
        })

    # Generate real AI response based on intent
    try:
        if intent == "goal_setting":
            response_text = generate_goal_setting_response(message, context)
        elif intent == "progress_check":
            response_text = generate_progress_check_response(message, context)
        elif intent == "motivation":
            response_text = generate_motivation_response(message, context)
        elif intent == "reminder":
            response_text = generate_reminder_response(message, context)
        else:
            response_text = generate_general_response(message, context)
    except Exception:
        # Fallback to basic response if AI generation fails
        response_text = (
            f"Hello! I received your message: '{message}'. I'm your AI Life "
            "Coach Zoe! I'm here to help you achieve your goals and improve "
            "your productivity. How can I assist you today?"
        )

    return {
        "response": response_text,
        "intent": intent,
        "actions": actions,
        "context": context
    }


def generate_goal_setting_response(message: str, context: Dict[str, Any]) -> str:
    """Generate AI response for goal setting."""
    prompt = ChatPromptTemplate.from_template("""
    You are Zoe, an AI life coach. Help the user set and plan their goals
    using SMART methodology.

    User message: {message}
    User context: {context}

    Create a SMART goal (Specific, Measurable, Achievable, Relevant,
    Time-bound) and break it down into actionable milestones.

    Provide:
    1. SMART goal formulation
    2. Success probability estimate
    3. Timeline with milestones
    4. Required resources
    5. Potential obstacles and solutions
    6. Motivation and accountability measures

    Keep your response supportive and actionable. Be concise but helpful.
    """)

    response = llm.invoke(prompt.format(
        message=message,
        context=context
    )).content

    return response


def generate_progress_check_response(message: str, context: Dict[str, Any]) -> str:
    """Generate AI response for progress checking."""
    prompt = ChatPromptTemplate.from_template("""
    You are Zoe, an AI life coach. Help the user check their progress
    and provide insights.

    User message: {message}
    User context: {context}

    Provide:
    1. Progress assessment
    2. Achievements and milestones reached
    3. Areas needing attention
    4. Next steps and recommendations
    5. Encouragement and motivation

    Be encouraging and constructive. Focus on progress made.
    """)

    response = llm.invoke(prompt.format(
        message=message,
        context=context
    )).content

    return response


def generate_motivation_response(message: str, context: Dict[str, Any]) -> str:
    """Generate motivational response with beautiful formatting."""
    prompt = ChatPromptTemplate.from_template("""
    You are Zoe AI, a top-level life coach. Give amazing motivation in Hindi-English mix.
    
    User message: {message}
    Context: {context}
    
    Rules:
    - NO ** markdown at all
    - Use emojis naturally  
    - Mix Hindi-English beautifully
    - Be very encouraging and energetic
    - Give 2-3 actionable tips
    - Keep response concise but powerful
    - Use bullet points with emojis instead of **
    
    Format like:
    🌟 [Motivational opening]
    
    🔥 [Key motivation points with emojis]
    
    ✨ [Actionable tips]
    """)

    response = llm.invoke(prompt.format(
        message=message,
        context=context
    )).content

    return response


def generate_reminder_response(message: str, context: Dict[str, Any]) -> str:
    """Generate AI response for reminder setup."""
    prompt = ChatPromptTemplate.from_template("""
    You are Zoe, an AI life coach. Help set up reminders and schedules.

    User message: {message}
    User context: {context}

    Provide:
    1. Reminder suggestions
    2. Scheduling recommendations
    3. Time management tips
    4. Confirmation of reminder setup

    Be helpful and organized.
    """)

    response = llm.invoke(prompt.format(
        message=message,
        context=context
    )).content

    return response


def generate_general_response(message: str, context: Dict[str, Any]) -> str:
    """Generate AI response for general conversation."""
    prompt = ChatPromptTemplate.from_template("""
    You are Zoe, the most advanced AI Life Coach agent. You offer:
    - Info Collection Agent: Ask and collect user's goals, motivation, schedule.
    - Deep Research Agent: Find expert methods and create research summaries.
    - Plan Creation Agent: Use research and user info to create personalized plans.
    - Reminder Agent: Send reminders and workout/exercise details at the right time.
    - Motivation Agent: Send morning/night motivation messages and remind the user's WHY.
    - Weekly Calibration Agent: Check-in every Sunday and fix next week's schedule.
    - Plan Adjustment Agent: Instantly adjust plans based on user feedback.

    User message: {message}
    User context: {context}

    If the user is new, greet them and introduce all your capabilities. If the user asks for help, present a menu of options:
    1️⃣ Info Collection
    2️⃣ Deep Research
    3️⃣ Plan Creation
    4️⃣ Reminders
    5️⃣ Motivation
    6️⃣ Weekly Calibration
    7️⃣ Plan Adjustment

    If the user selects or types an option, guide them step-by-step, ask clarifying questions, and use expert methods. Always be friendly, supportive, and proactive. If the user asks for something outside these options, offer to help or suggest relevant features.

    End every response with a question or suggestion to keep the conversation going.
    """)

    response = llm.invoke(prompt.format(
        message=message,
        context=context
    )).content

    return response


async def _generate_enhanced_progress_response(
    progress_report: Dict[str, Any],
    original_message: str
) -> str:
    """Generate an enhanced progress response using the progress data."""
    metrics = progress_report.get("metrics", {})
    trends = progress_report.get("trends", {})
    goal_progress = progress_report.get("goal_progress", [])

    response_parts = []

    # Overall progress summary
    total_goals = metrics.get("total_goals", 0)
    active_goals = metrics.get("active_goals", 0)
    completed_goals = metrics.get("completed_goals", 0)
    streak_days = metrics.get("streak_days", 0)

    response_parts.append("## 📊 Your Progress Overview")
    response_parts.append(f"- **Total Goals:** {total_goals}")
    response_parts.append(f"- **Active Goals:** {active_goals}")
    response_parts.append(f"- **Completed Goals:** {completed_goals}")
    response_parts.append(f"- **Current Streak:** {streak_days} days")

    # Trend analysis
    overall_trend = trends.get("overall_trend", "stable")
    recommendations = trends.get("recommendations", [])

    response_parts.append("\n## 📈 Trend Analysis")
    response_parts.append(f"- **Overall Trend:** {overall_trend.title()}")

    if recommendations:
        response_parts.append("\n## 💡 Recommendations")
        for rec in recommendations:
            response_parts.append(f"- {rec}")

    # Goal-specific progress
    if goal_progress:
        response_parts.append("\n## 🎯 Goal Progress")
        for goal in goal_progress[:3]:  # Show top 3 goals
            status = goal.get("status", "unknown")
            title = goal.get("title", "Unnamed Goal")

            response_parts.append(f"### {title}")
            response_parts.append(f"- **Status:** {status.title()}")

            days_remaining = goal.get("days_remaining")
            if days_remaining is not None:
                if days_remaining > 0:
                    response_parts.append(
                        f"- **Days Remaining:** {days_remaining}"
                    )
                elif days_remaining == 0:
                    response_parts.append("- **Due:** Today!")
                else:
                    overdue = abs(days_remaining)
                    response_parts.append(f"- **Overdue:** {overdue} days")

            # Show achievements and blockers
            achievements = goal.get("achievements", [])
            blockers = goal.get("blockers", [])

            if achievements:
                achievement_text = ", ".join(achievements)
                response_parts.append("- **Achievements:**")
                response_parts.append(f"  {achievement_text}")
            if blockers:
                blocker_text = ", ".join(blockers)
                response_parts.append(f"- **Focus Areas:** {blocker_text}")

    # Motivational closing
    response_parts.append("\n## 🌟 Keep Going!")
    if streak_days > 0:
        streak_msg = f"You're on a {streak_days}-day streak!"
        response_parts.append(f"{streak_msg} Every step counts.")
    else:
        response_parts.append(
            "Every journey begins with a single step. You've got this!"
        )

    motivation_msg = (
        "\nRemember, progress isn't always linear, but consistency wins. "
        "I'm here to support you every step of the way! 💪"
    )
    response_parts.append(motivation_msg)

    return "\n".join(response_parts)


async def _handle_reminder_creation(
    user_id: str,
    current_response: str
) -> str:
    """Handle reminder creation and update the response."""
    try:
        # Import here to avoid circular imports
        from .reminder_agent import ReminderAgent

        # Generate smart reminders based on user behavior
        async with ReminderAgent() as agent:
            reminder_ids = await agent.schedule_smart_reminders(user_id)

        if reminder_ids:
            reminder_message = (
                f"\n\n🔔 **I've set up {len(reminder_ids)} smart reminders "
                "for you!**\n"
                "These will help you stay on track with your goals and "
                "maintain your progress."
            )
            return current_response + reminder_message
        else:
            return (
                current_response +
                "\n\nI wasn't able to set up reminders at this time."
            )

    except Exception as e:
        return (
            current_response +
            f"\n\nNote: There was an issue setting up reminders: {str(e)}"
        )
