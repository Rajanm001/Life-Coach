import asyncio
import logging
import requests
import random
from datetime import datetime, timedelta
from life_coach.agents.coaching_workflow import process_user_message
from typing import Dict, Any, Optional, List

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from life_coach.config.settings import settings
logger = logging.getLogger(__name__)

"""THE ULTIMATE ADVANCED LIFE COACH BOT - ZOE AI - ALL ENGLISH RESPONSES"""

class UltimateLifeCoachBot:
	def __init__(self):
		self.application = None
		self.user_sessions: Dict[str, Dict[str, Any]] = {}
		self.user_profiles: Dict[str, Dict[str, Any]] = {}
		self.agent_states: Dict[str, Dict[str, Any]] = {}
		self.daily_challenges = self._load_daily_challenges()
		self.motivational_quotes = self._load_quotes()
		self.research_database = self._load_research_data()
		self._initialize_application()

	def _load_daily_challenges(self):
		return [
			"🌅 Complete a 10-minute morning meditation session",
			"💪 Do 25 push-ups or bodyweight squats today",
			"📚 Read an inspiring book for 20 minutes",
			"🚶‍♂️ Take a 2000-step energizing walk outside",
			"💧 Drink 10 glasses of pure water throughout the day",
			"😊 Practice gratitude by writing down 5 things you're thankful for",
			"🎨 Spend 15 minutes on a creative activity (draw, write, sing)",
			"📝 Journal your thoughts and feelings for 10 minutes",
			"🤝 Have a meaningful conversation with someone you care about",
			"🧘‍♀️ Practice deep breathing exercises for 7 minutes",
			"🏃‍♂️ Do a 15-minute high-energy workout",
			"🌱 Learn something completely new for 20 minutes",
			"🎵 Listen to uplifting music and dance for 10 minutes",
			"📞 Call someone you haven't spoken to in a while",
			"🌟 Perform a random act of kindness today"
		]

	def _load_quotes(self):
		return [
			"✨ The only way to do great work is to love what you do! - Steve Jobs",
			"🚀 Success is not final, failure is not fatal: it is the courage to continue that counts! - Winston Churchill",
			"💪 Believe you can and you're halfway there! - Theodore Roosevelt",
			"🌟 The future belongs to those who believe in the beauty of their dreams! - Eleanor Roosevelt",
			"🎯 It is during our darkest moments that we must focus to see the light! - Aristotle",
			"🔥 Your limitation—it's only your imagination!",
			"💎 Great things never come from comfort zones!",
			"🌈 Dream it. Wish it. Do it!",
			"⚡ Success doesn't just find you. You have to go out and get it!",
			"🏆 The harder you work for something, the greater you'll feel when you achieve it!",
			"🌅 Don't stop when you're tired. Stop when you're done!",
			"💫 Wake up with determination. Go to bed with satisfaction!",
			"🎪 Do something today that your future self will thank you for!",
			"🦋 Little progress is still progress!",
			"🌺 The comeback is always stronger than the setback!"
		]

	def _load_research_data(self):
		return {
			"fitness": [
				"🏋️‍♂️ High-Intensity Interval Training (HIIT) burns 25-30% more calories than other forms of exercise",
				"🚶‍♀️ Walking 10,000 steps daily can reduce the risk of chronic diseases by 40%",
				"💪 Strength training 2-3 times per week increases metabolism for up to 48 hours post-workout"
			],
			"productivity": [
				"⏰ The Pomodoro Technique increases focus by 25% and reduces mental fatigue",
				"📝 People who write down their goals are 42% more likely to achieve them",
				"🧠 Taking breaks every 90 minutes optimizes cognitive performance and creativity"
			],
			"mental_health": [
				"🧘‍♀️ Daily meditation for 10 minutes reduces stress hormones by 23%",
				"😊 Practicing gratitude increases happiness levels by 25% within 3 weeks",
				"🌿 Spending time in nature reduces anxiety and improves mood by 50%"
			],
			"learning": [
				"📚 The spacing effect: Reviewing material at increasing intervals improves retention by 200%",
				"🎯 Active recall is 3x more effective than passive reading for long-term memory",
				"💡 Teaching others what you learn increases your own understanding by 90%"
			]
		}

	def _initialize_application(self):
		if not settings.telegram_bot_token:
			logger.warning("TELEGRAM_BOT_TOKEN not found - bot will not be fully initialized")
			return
		try:
			self.application = (
				Application.builder()
				.token(settings.telegram_bot_token)
				.build()
			)
			# Add all command handlers
			self.application.add_handler(CommandHandler("start", self.start_command))
			self.application.add_handler(CommandHandler("help", self.help_command))
			self.application.add_handler(CommandHandler("profile", self.profile_command))
			self.application.add_handler(CommandHandler("goals", self.goals_command))
			self.application.add_handler(CommandHandler("progress", self.progress_command))
			self.application.add_handler(CommandHandler("motivation", self.motivation_command))
			self.application.add_handler(CommandHandler("plan", self.plan_command))
			self.application.add_handler(CommandHandler("reminders", self.reminders_command))
			self.application.add_handler(CommandHandler("research", self.research_command))
			self.application.add_handler(CommandHandler("calibrate", self.calibrate_command))
			self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
			self.application.add_handler(CallbackQueryHandler(self.handle_callback_query))
			logger.info("Ultimate Life Coach Bot initialized successfully")
		except Exception as e:
			logger.error(f"Failed to initialize Telegram application: {e}")
			self.application = None

	async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		
		# Initialize user profile
		if user_id not in self.user_profiles:
			self.user_profiles[user_id] = {
				"name": user.first_name,
				"goals": [],
				"achievements": 0,
				"streak": 0,
				"level": "Beginner",
				"preferences": {},
				"plan": {},
				"reminders": [],
				"progress_score": 0
			}
		
		photo_url = "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&h=600&fit=crop"
		
		welcome_message = (
			f"🌟 <b>Welcome to ZOE AI - Your Ultimate Life Coach!</b> 🌟\n\n"
			f"👋 Hello {user.first_name}! I'm <b>ZOE</b>, your advanced AI Life Coach powered by 7 specialized agents\n\n"
			f"🎯 <b>My 7 Specialized Coaching Agents:</b>\n\n"
			f"📝 <b>Info Collection Agent</b> - Gathers your goals, motivations & schedule\n"
			f"🔬 <b>Deep Research Agent</b> - Finds expert methods & builds research summaries\n"
			f"📋 <b>Plan Creation Agent</b> - Creates personalized plans using research + your info\n"
			f"⏰ <b>Reminder Agent</b> - Sends timely reminders with workout/exercise details\n"
			f"💪 <b>Motivation Agent</b> - Provides morning/night motivation & reminds your WHY\n"
			f"📅 <b>Weekly Calibration Agent</b> - Sunday check-ins & next week planning\n"
			f"🔄 <b>Plan Adjustment Agent</b> - Instantly adjusts plans based on your feedback\n\n"
			f"✨ <b>Choose Your Coaching Experience:</b>"
		)
		
		keyboard = [
			[
				InlineKeyboardButton("📝 Info Collection", callback_data="info_agent"),
				InlineKeyboardButton("🔬 Research Lab", callback_data="research_agent")
			],
			[
				InlineKeyboardButton("📋 Master Planning", callback_data="planning_agent"),
				InlineKeyboardButton("⏰ Smart Reminders", callback_data="reminder_agent")
			],
			[
				InlineKeyboardButton("💪 Motivation Hub", callback_data="motivation_agent"),
				InlineKeyboardButton("📅 Weekly Calibration", callback_data="calibration_agent")
			],
			[
				InlineKeyboardButton("🔄 Plan Adjustment", callback_data="adjustment_agent"),
				InlineKeyboardButton("🎯 Quick Goal Setup", callback_data="quick_goal")
			],
			[
				InlineKeyboardButton("📊 Progress Dashboard", callback_data="progress_dashboard"),
				InlineKeyboardButton("🏆 Achievement Center", callback_data="achievements")
			],
			[
				InlineKeyboardButton("🎨 Daily Challenge", callback_data="daily_challenge"),
				InlineKeyboardButton("💎 Habit Builder", callback_data="habit_builder")
			],
			[
				InlineKeyboardButton("🌟 Personal Insights", callback_data="insights"),
				InlineKeyboardButton("🚀 Life Optimization", callback_data="optimization")
			]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		try:
			await update.message.reply_photo(
				photo=photo_url,
				caption=welcome_message,
				reply_markup=reply_markup,
				parse_mode="HTML"
			)
		except:
			await update.message.reply_text(
				welcome_message,
				reply_markup=reply_markup,
				parse_mode="HTML"
			)

	# Individual agent command handlers
	async def goals_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		await self._activate_info_collection_agent(update, context)

	async def progress_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		await self._show_progress_dashboard(update, context)

	async def motivation_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		await self._activate_motivation_agent(update, context)

	async def plan_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		await self._activate_planning_agent(update, context)

	async def reminders_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		await self._activate_reminder_agent(update, context)

	async def research_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		await self._activate_research_agent(update, context)

	async def calibrate_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		await self._activate_calibration_agent(update, context)

	# Specialized Agent Implementations
	async def _activate_info_collection_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		
		message = (
			"📝 <b>Info Collection Agent Activated!</b>\n\n"
			"🎯 <b>Let's build your complete success profile!</b>\n\n"
			"<b>Please share the following information:</b>\n\n"
			"🔸 <b>Main Goals:</b> What do you want to achieve? (career, health, personal)\n"
			"🔸 <b>Motivation:</b> What drives you? What's your WHY?\n"
			"🔸 <b>Daily Schedule:</b> What does your typical day look like?\n"
			"🔸 <b>Challenges:</b> What obstacles do you currently face?\n"
			"🔸 <b>Preferences:</b> Morning person or night owl? Prefer structure or flexibility?\n"
			"🔸 <b>Timeline:</b> When do you want to achieve your main goal?\n"
			"🔸 <b>Resources:</b> What tools, time, or support do you have available?\n\n"
			"💬 <b>Just type your answers naturally, and I'll organize everything perfectly!</b>\n\n"
			"✨ <i>The more details you share, the better I can customize your coaching experience!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("🔬 Get Research", callback_data="research_agent")],
			[InlineKeyboardButton("📋 Create Plan", callback_data="planning_agent")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		# Mark agent as active
		self.agent_states[user_id] = {"active_agent": "info_collection"}
		
		if hasattr(update, 'callback_query') and update.callback_query:
			await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
		else:
			await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

	async def _activate_research_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		
		# Get user's goals from profile for contextual research
		user_profile = self.user_profiles.get(user_id, {})
		
		message = (
			"🔬 <b>Deep Research Agent Ready!</b>\n\n"
			"🧠 <b>Expert knowledge compilation at your service!</b>\n\n"
			"<b>I can research and provide expert insights on:</b>\n\n"
			"💪 <b>Fitness & Health:</b> Workout routines, nutrition, wellness strategies\n"
			"🧠 <b>Productivity:</b> Time management, focus techniques, efficiency methods\n"
			"📚 <b>Learning:</b> Study techniques, skill development, memory improvement\n"
			"😊 <b>Mental Health:</b> Stress management, mindfulness, emotional wellness\n"
			"💼 <b>Career:</b> Professional development, leadership, goal achievement\n"
			"💰 <b>Finance:</b> Money management, investment strategies, financial planning\n"
			"🎨 <b>Creativity:</b> Innovation techniques, artistic development, inspiration\n\n"
			"<b>What topic would you like me to research for you?</b>\n\n"
			"💡 <i>I'll compile the latest expert methods, scientific findings, and actionable strategies!</i>"
		)
		
		# Add some quick research options based on common goals
		keyboard = [
			[InlineKeyboardButton("💪 Fitness Research", callback_data="research_fitness")],
			[InlineKeyboardButton("🧠 Productivity Research", callback_data="research_productivity")],
			[InlineKeyboardButton("📚 Learning Research", callback_data="research_learning")],
			[InlineKeyboardButton("😊 Mental Health Research", callback_data="research_mental")],
			[InlineKeyboardButton("📋 Create Plan from Research", callback_data="planning_agent")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		self.agent_states[user_id] = {"active_agent": "research"}
		
		if hasattr(update, 'callback_query') and update.callback_query:
			await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
		else:
			await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

	async def _activate_planning_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		
		message = (
			"📋 <b>Master Plan Creation Agent Online!</b>\n\n"
			"🎯 <b>Let's build your personalized success blueprint!</b>\n\n"
			"<b>I'll create a comprehensive plan including:</b>\n\n"
			"🔸 <b>Goal Breakdown:</b> Main goals divided into actionable steps\n"
			"🔸 <b>Timeline & Milestones:</b> Clear deadlines and checkpoints\n"
			"🔸 <b>Daily Actions:</b> Specific tasks for each day\n"
			"🔸 <b>Weekly Reviews:</b> Progress assessment schedule\n"
			"🔸 <b>Resource Allocation:</b> Time, tools, and energy distribution\n"
			"🔸 <b>Contingency Plans:</b> Backup strategies for obstacles\n"
			"🔸 <b>Motivation Boosters:</b> Built-in reward and encouragement system\n\n"
			"<b>What type of plan do you need?</b>\n\n"
			"💫 <i>I'll use your info and research data to craft the perfect strategy!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("🏋️‍♂️ Fitness Plan", callback_data="plan_fitness")],
			[InlineKeyboardButton("💼 Career Plan", callback_data="plan_career")],
			[InlineKeyboardButton("📚 Learning Plan", callback_data="plan_learning")],
			[InlineKeyboardButton("💰 Financial Plan", callback_data="plan_financial")],
			[InlineKeyboardButton("🎯 Custom Goal Plan", callback_data="plan_custom")],
			[InlineKeyboardButton("⏰ Set Reminders", callback_data="reminder_agent")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		self.agent_states[user_id] = {"active_agent": "planning"}
		
		if hasattr(update, 'callback_query') and update.callback_query:
			await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
		else:
			await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

	async def _activate_reminder_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		
		message = (
			"⏰ <b>Smart Reminder Agent Activated!</b>\n\n"
			"🔔 <b>Never miss anything important again!</b>\n\n"
			"<b>I can set up intelligent reminders for:</b>\n\n"
			"🏋️‍♂️ <b>Workout Sessions:</b> With warm-up, exercise details, and cool-down\n"
			"💊 <b>Health Routines:</b> Medications, supplements, health checks\n"
			"💧 <b>Hydration:</b> Water intake reminders throughout the day\n"
			"🍎 <b>Nutrition:</b> Meal times, healthy eating prompts\n"
			"📚 <b>Learning:</b> Study sessions, skill practice, reading time\n"
			"🧘‍♀️ <b>Wellness:</b> Meditation, breathing exercises, breaks\n"
			"💼 <b>Work Tasks:</b> Important deadlines, meetings, reviews\n"
			"🎯 <b>Goal Actions:</b> Daily steps toward your objectives\n\n"
			"<b>What would you like reminders for?</b>\n\n"
			"⚡ <i>I'll include motivational messages and detailed instructions with each reminder!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("🏋️‍♂️ Workout Reminders", callback_data="remind_workout")],
			[InlineKeyboardButton("💧 Hydration Reminders", callback_data="remind_hydration")],
			[InlineKeyboardButton("📚 Learning Reminders", callback_data="remind_learning")],
			[InlineKeyboardButton("🧘‍♀️ Wellness Reminders", callback_data="remind_wellness")],
			[InlineKeyboardButton("🎯 Goal Reminders", callback_data="remind_goals")],
			[InlineKeyboardButton("📋 View My Plans", callback_data="planning_agent")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		self.agent_states[user_id] = {"active_agent": "reminders"}
		
		if hasattr(update, 'callback_query') and update.callback_query:
			await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
		else:
			await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

	async def _activate_motivation_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		
		quote = random.choice(self.motivational_quotes)
		
		message = (
			"💪 <b>Motivation Agent Supercharged!</b>\n\n"
			f"🌟 <i>{quote}</i>\n\n"
			"🔥 <b>Your personal motivation system includes:</b>\n\n"
			"🌅 <b>Morning Energizers:</b> Power-up messages to start your day strong\n"
			"🌙 <b>Evening Reflections:</b> Peaceful wind-down and gratitude reminders\n"
			"🎯 <b>Goal Reminders:</b> Regular WHY reinforcement and purpose clarity\n"
			"💎 <b>Achievement Celebrations:</b> Recognition of your progress and wins\n"
			"⚡ <b>Instant Boosts:</b> On-demand motivation when you need it most\n"
			"🏆 <b>Success Visualization:</b> Guided imagery for goal achievement\n"
			"💫 <b>Mindset Shifts:</b> Positive reframing and limiting belief busters\n\n"
			"<b>What type of motivation do you need right now?</b>\n\n"
			"🚀 <i>I'll customize the perfect motivational experience for you!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("🌅 Morning Motivation", callback_data="morning_boost")],
			[InlineKeyboardButton("🌙 Evening Reflection", callback_data="evening_reflection")],
			[InlineKeyboardButton("🎯 Goal Reminder", callback_data="goal_reminder")],
			[InlineKeyboardButton("⚡ Instant Energy", callback_data="instant_energy")],
			[InlineKeyboardButton("🏆 Celebrate Success", callback_data="celebrate_success")],
			[InlineKeyboardButton("📝 Set Goals", callback_data="info_agent")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		self.agent_states[user_id] = {"active_agent": "motivation"}
		
		if hasattr(update, 'callback_query') and update.callback_query:
			await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
		else:
			await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

	async def _activate_calibration_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		
		today = datetime.now()
		week_day = today.strftime("%A")
		
		message = (
			"📅 <b>Weekly Calibration Agent Ready!</b>\n\n"
			f"📆 <b>Today is {week_day} - Perfect time for life optimization!</b>\n\n"
			"<b>Your weekly calibration includes:</b>\n\n"
			"📊 <b>Progress Review:</b> Analyze this week's achievements and challenges\n"
			"🎯 <b>Goal Assessment:</b> Evaluate progress toward your main objectives\n"
			"🔄 <b>Plan Adjustments:</b> Fine-tune strategies based on what's working\n"
			"📈 <b>Success Metrics:</b> Measure key performance indicators\n"
			"🌟 <b>Next Week Planning:</b> Set priorities and schedule for upcoming week\n"
			"💡 <b>Insights & Learnings:</b> Extract valuable lessons from experiences\n"
			"🏆 <b>Celebration Time:</b> Acknowledge wins and build momentum\n\n"
			"<b>Let's start your weekly calibration:</b>\n\n"
			"✨ <i>This systematic review will supercharge your next week's performance!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("📊 Review This Week", callback_data="review_week")],
			[InlineKeyboardButton("🎯 Assess Goals", callback_data="assess_goals")],
			[InlineKeyboardButton("📈 Check Metrics", callback_data="check_metrics")],
			[InlineKeyboardButton("🌟 Plan Next Week", callback_data="plan_next_week")],
			[InlineKeyboardButton("🏆 Celebrate Wins", callback_data="celebrate_wins")],
			[InlineKeyboardButton("🔄 Adjust Plans", callback_data="adjustment_agent")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		self.agent_states[user_id] = {"active_agent": "calibration"}
		
		if hasattr(update, 'callback_query') and update.callback_query:
			await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
		else:
			await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

	async def _activate_adjustment_agent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		user_id = str(user.id)
		
		message = (
			"🔄 <b>Plan Adjustment Agent Online!</b>\n\n"
			"⚡ <b>Instant plan optimization based on your feedback!</b>\n\n"
			"<b>I can quickly adjust:</b>\n\n"
			"⏰ <b>Timelines:</b> Speed up or slow down goal achievement schedules\n"
			"🎯 <b>Targets:</b> Modify goal parameters and success metrics\n"
			"📊 <b>Strategies:</b> Change approaches based on what's working\n"
			"🔄 <b>Routines:</b> Adapt daily and weekly schedules\n"
			"💪 <b>Difficulty Levels:</b> Increase or decrease challenge intensity\n"
			"🛠️ <b>Methods:</b> Switch techniques and tools for better results\n"
			"📈 <b>Focus Areas:</b> Shift priorities based on current needs\n\n"
			"<b>What needs adjustment in your current plan?</b>\n\n"
			"💫 <i>Just tell me what's not working or what you want to change, and I'll optimize it instantly!</i>"
		)
		
		keyboard = [
			[InlineKeyboardButton("⏰ Adjust Timeline", callback_data="adjust_timeline")],
			[InlineKeyboardButton("🎯 Change Goals", callback_data="adjust_goals")],
			[InlineKeyboardButton("📊 Modify Strategy", callback_data="adjust_strategy")],
			[InlineKeyboardButton("🔄 Update Routine", callback_data="adjust_routine")],
			[InlineKeyboardButton("💪 Change Difficulty", callback_data="adjust_difficulty")],
			[InlineKeyboardButton("📋 View Current Plan", callback_data="planning_agent")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		self.agent_states[user_id] = {"active_agent": "adjustment"}
		
		if hasattr(update, 'callback_query') and update.callback_query:
			await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode="HTML")
		else:
			await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="HTML")

	async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		user = update.effective_user
		message_text = update.message.text
		user_id = str(user.id)
		
		# Check if any agent is currently active
		active_agent = self.agent_states.get(user_id, {}).get("active_agent")
		
		await update.message.reply_chat_action("typing")
		
		try:
			# Route message to appropriate agent or general processing
			if active_agent:
				response = await self._process_agent_message(user_id, message_text, active_agent)
			else:
				# General message processing
				user_context = self.user_sessions.get(user_id, {})
				result = process_user_message(
					user_id=user_id,
					message=message_text,
					context=user_context
				)
				response = self._format_english_response(result["response"], result.get("intent", "general"))
			
			# Update user session
			self.user_sessions[user_id] = {
				**self.user_sessions.get(user_id, {}),
				"last_message": message_text,
				"last_response": response,
				"session_count": self.user_sessions.get(user_id, {}).get("session_count", 0) + 1
			}
			
			# Get contextual quick actions
			reply_markup = self._get_contextual_actions(active_agent or "general")
			
			await update.message.reply_text(
				response,
				reply_markup=reply_markup,
				parse_mode="HTML"
			)
			
		except Exception as e:
			logger.error(f"Error processing message from user {user_id}: {str(e)}")
			await self._send_error_recovery(update)

	async def _process_agent_message(self, user_id: str, message: str, agent_type: str) -> str:
		"""Process message based on active agent"""
		if agent_type == "info_collection":
			return await self._process_info_collection(user_id, message)
		elif agent_type == "research":
			return await self._process_research_request(user_id, message)
		elif agent_type == "planning":
			return await self._process_planning_request(user_id, message)
		elif agent_type == "reminders":
			return await self._process_reminder_setup(user_id, message)
		elif agent_type == "motivation":
			return await self._process_motivation_request(user_id, message)
		elif agent_type == "calibration":
			return await self._process_calibration_data(user_id, message)
		elif agent_type == "adjustment":
			return await self._process_adjustment_request(user_id, message)
		else:
			return self._format_english_response("I'm here to help you achieve your goals!", "general")

	async def _process_info_collection(self, user_id: str, message: str) -> str:
		"""Process information collection from user"""
		# Store user information in profile
		if user_id not in self.user_profiles:
			self.user_profiles[user_id] = {}
		
		# Simple keyword-based categorization (in real implementation, use NLP)
		profile = self.user_profiles[user_id]
		
		if "goal" in message.lower():
			profile["goals"] = profile.get("goals", []) + [message]
		if "motivat" in message.lower() or "why" in message.lower():
			profile["motivation"] = message
		if "schedule" in message.lower() or "time" in message.lower():
			profile["schedule"] = message
		if "challenge" in message.lower() or "problem" in message.lower():
			profile["challenges"] = message
		
		response = (
			"📝 <b>Information Successfully Collected!</b>\n\n"
			"✅ <b>I've added your details to your profile</b>\n\n"
			"🎯 <b>Based on what you've shared, I can now:</b>\n\n"
			"🔬 Research expert methods specifically for your goals\n"
			"📋 Create a personalized action plan\n"
			"⏰ Set up intelligent reminders\n"
			"💪 Provide targeted motivation\n\n"
			"<b>What would you like me to do next?</b>\n\n"
			"💡 <i>The more you share, the better I can customize your coaching!</i>"
		)
		
		return response

	def _format_english_response(self, response: str, intent: str) -> str:
		"""Format all responses in clear English only"""
		# Remove any markdown and ensure English-only responses
		response = response.replace("**", "").replace("*", "")
		
		# Add appropriate emoji headers based on intent
		if intent == "goal_setting":
			return f"🎯 <b>Goal Setting Assistant</b>\n\n{response}\n\n✨ <i>Let's make your dreams reality!</i>"
		elif intent == "motivation":
			return f"💪 <b>Motivation Boost</b>\n\n{response}\n\n🔥 <i>You've got this! Keep pushing forward!</i>"
		elif intent == "planning":
			return f"📋 <b>Strategic Planning</b>\n\n{response}\n\n🚀 <i>Time to execute with precision!</i>"
		elif intent == "reminder":
			return f"⏰ <b>Smart Reminder System</b>\n\n{response}\n\n🎯 <i>I'll keep you perfectly on track!</i>"
		elif intent == "progress_check":
			return f"📊 <b>Progress Analysis</b>\n\n{response}\n\n🏆 <i>Your growth is incredible!</i>"
		else:
			return f"🤖 <b>ZOE AI Coach</b>\n\n{response}\n\n💫 <i>How else can I help you succeed?</i>"

	def _get_contextual_actions(self, context: str) -> InlineKeyboardMarkup:
		"""Get contextual quick action buttons"""
		if context == "info_collection":
			keyboard = [
				[InlineKeyboardButton("🔬 Get Research", callback_data="research_agent")],
				[InlineKeyboardButton("📋 Create Plan", callback_data="planning_agent")]
			]
		elif context == "research":
			keyboard = [
				[InlineKeyboardButton("📋 Create Plan", callback_data="planning_agent")],
				[InlineKeyboardButton("📝 Update Info", callback_data="info_agent")]
			]
		elif context == "planning":
			keyboard = [
				[InlineKeyboardButton("⏰ Set Reminders", callback_data="reminder_agent")],
				[InlineKeyboardButton("💪 Get Motivated", callback_data="motivation_agent")]
			]
		else:
			keyboard = [
				[InlineKeyboardButton("🎯 Set Goals", callback_data="info_agent")],
				[InlineKeyboardButton("💪 Get Motivated", callback_data="motivation_agent")],
				[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
			]
		
		return InlineKeyboardMarkup(keyboard)

	async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
		query = update.callback_query
		await query.answer()
		option = query.data
		user = query.from_user
		user_id = str(user.id)
		
		# Route to appropriate agent
		if option == "info_agent":
			await self._activate_info_collection_agent(update, context)
		elif option == "research_agent":
			await self._activate_research_agent(update, context)
		elif option == "planning_agent":
			await self._activate_planning_agent(update, context)
		elif option == "reminder_agent":
			await self._activate_reminder_agent(update, context)
		elif option == "motivation_agent":
			await self._activate_motivation_agent(update, context)
		elif option == "calibration_agent":
			await self._activate_calibration_agent(update, context)
		elif option == "adjustment_agent":
			await self._activate_adjustment_agent(update, context)
		elif option == "main_menu":
			await self.start_command(update, context)
		else:
			await self._handle_specific_action(update, context, option)

	async def _handle_specific_action(self, update: Update, context: ContextTypes.DEFAULT_TYPE, action: str):
		"""Handle specific action callbacks"""
		user = update.callback_query.from_user
		user_id = str(user.id)
		
		responses = {
			"morning_boost": (
				"🌅 <b>Morning Power-Up Activated!</b>\n\n"
				"☀️ <b>Good morning, champion! Today is your day to shine!</b>\n\n"
				"💪 <b>Your morning energy boosters:</b>\n\n"
				"🔸 Take 5 deep breaths and feel your power\n"
				"🔸 Visualize achieving your main goal today\n"
				"🔸 Remind yourself: I am capable and strong\n"
				"🔸 Focus on your #1 priority for today\n"
				"🔸 Smile and embrace the possibilities ahead\n\n"
				"🚀 <b>You're going to crush it today!</b>"
			),
			"instant_energy": (
				"⚡ <b>Instant Energy Boost Delivered!</b>\n\n"
				"🔥 <b>Right now, you have everything you need to succeed!</b>\n\n"
				"💎 <b>Quick energy activators:</b>\n\n"
				"🔸 Stand up and do 10 jumping jacks\n"
				"🔸 Drink a full glass of water\n"
				"🔸 Listen to your favorite high-energy song\n"
				"🔸 Recall your biggest recent win\n"
				"🔸 Take action on one small task immediately\n\n"
				"⚡ <b>Feel that energy flowing through you!</b>"
			),
			"research_fitness": self._get_fitness_research(),
			"research_productivity": self._get_productivity_research(),
			"daily_challenge": f"🎨 <b>Today's Epic Challenge!</b>\n\n{random.choice(self.daily_challenges)}\n\n🏆 <b>Ready to level up your day?</b>"
		}
		
		reply = responses.get(action, "🤖 <b>ZOE AI at your service!</b> How can I help you achieve greatness today?")
		
		keyboard = [
			[InlineKeyboardButton("🎯 Set New Goal", callback_data="info_agent")],
			[InlineKeyboardButton("📋 Create Plan", callback_data="planning_agent")],
			[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		await update.callback_query.edit_message_text(reply, reply_markup=reply_markup, parse_mode="HTML")

	def _get_fitness_research(self) -> str:
		return (
			"🔬 <b>Fitness Research Summary</b>\n\n"
			"💪 <b>Latest Expert Findings:</b>\n\n"
			"🔸 <b>HIIT Training:</b> 15-20 minutes of high-intensity intervals burn more calories than 45 minutes of steady cardio\n"
			"🔸 <b>Strength Training:</b> 2-3 sessions per week increase metabolism for up to 48 hours post-workout\n"
			"🔸 <b>Progressive Overload:</b> Gradually increasing weight/reps every 1-2 weeks ensures continuous progress\n"
			"🔸 <b>Recovery:</b> 7-9 hours of sleep is crucial for muscle repair and growth\n"
			"🔸 <b>Nutrition Timing:</b> Protein within 30 minutes post-workout optimizes muscle synthesis\n\n"
			"📋 <b>Ready to create your personalized fitness plan?</b>"
		)

	def _get_productivity_research(self) -> str:
		return (
			"🔬 <b>Productivity Research Summary</b>\n\n"
			"🧠 <b>Science-Backed Methods:</b>\n\n"
			"🔸 <b>Pomodoro Technique:</b> 25-minute focused work sessions increase productivity by 25%\n"
			"🔸 <b>Time Blocking:</b> Scheduling specific time slots for tasks reduces decision fatigue\n"
			"🔸 <b>Single-Tasking:</b> Focusing on one task at a time improves quality and speed by 40%\n"
			"🔸 <b>Morning Routine:</b> Consistent wake-up and morning routine boosts daily performance\n"
			"🔸 <b>Energy Management:</b> Working during your peak energy hours can double output\n\n"
			"📋 <b>Let's build your productivity system!</b>"
		)

	async def send_message(self, chat_id: str, message: str):
		if self.application:
			await self.application.bot.send_message(chat_id=chat_id, text=message)
			return True
		return False

	async def stop_bot(self):
		if self.application:
			await self.application.stop()
			logger.info("Ultimate Life Coach Bot stopped")

	async def start_bot(self):
		if not self.application:
			raise ValueError("Telegram application not initialized")
		logger.info("Ultimate Life Coach Bot with 7 agents ready to transform lives!")
		
		# Clear old updates
		import httpx
		token = settings.telegram_bot_token
		url = f"https://api.telegram.org/bot{token}/getUpdates"
		try:
			response = httpx.get(url, params={"offset": -1})
			logger.info("Cleared old updates.")
		except Exception as e:
			logger.error(f"Error clearing old updates: {e}")
		
		self.application.run_polling(allowed_updates=Update.ALL_TYPES)

# Create the ultimate bot instance
telegram_bot = UltimateLifeCoachBot()
