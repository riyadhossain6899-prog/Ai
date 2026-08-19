import os
import json
import time
import threading
import requests
import telebot

from concurrent.futures import ThreadPoolExecutor, as_completed
from telebot import types


# ============================================================
# CONFIG
# ============================================================

BOT_TOKEN = "8437498770:AAGVbHK4cFNkGnudrviD6vqs3muh4ZQJ7gU"

# নিজের Telegram numeric ID
ADMIN_ID = 8036086068

API_FILE = "apis.json"

API_TIMEOUT = 12

MAX_WORKERS = 7


# ============================================================
# DEFAULT API
# ============================================================

DEFAULT_APIS = [
    {
        "name": "Gemini",
        "url": "https://r-bots-free-apis.co08.art/api/gemini",
        "enabled": True,
        "prompt": ""
    },
    {
        "name": "DeepSeek R1",
        "url": "https://r-bots-free-apis.co08.art/api/deepseek-r1",
        "enabled": True,
        "prompt": ""
    },
    {
        "name": "DeepSeek V3",
        "url": "https://r-bots-free-apis.co08.art/api/deepseek-v3",
        "enabled": True,
        "prompt": ""
    },
    {
        "name": "Cohere",
        "url": "https://r-bots-free-apis.co08.art/api/cohere",
        "enabled": True,
        "prompt": ""
    },
    {
        "name": "Qwen",
        "url": "https://r-bots-free-apis.co08.art/api/qwen",
        "enabled": True,
        "prompt": ""
    },
    {
        "name": "Llama Meta",
        "url": "https://r-bots-free-apis.co08.art/api/llama-meta",
        "enabled": True,
        "prompt": ""
    },
    {
        "name": "GPTLogic",
        "url": "https://r-bots-free-apis.co08.art/api/gptlogic",
        "enabled": True,
        "prompt": "be friendly"
    }
]


# ============================================================
# BOT
# ============================================================

bot = telebot.TeleBot(
    BOT_TOKEN,
    parse_mode="HTML"
)


# ============================================================
# GLOBAL DATA
# ============================================================

users = set()
blocked_users = set()

stats = {
    "messages": 0,
    "success": 0,
    "failed": 0,
    "api_requests": 0
}

data_lock = threading.Lock()


# ============================================================
# API FILE
# ============================================================

def save_apis(data):

    try:
        with open(
            API_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=2
            )

    except Exception as e:

        print("Save API error:", e)


def load_apis():

    if not os.path.exists(API_FILE):

        save_apis(DEFAULT_APIS)

        return DEFAULT_APIS.copy()

    try:

        with open(
            API_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if isinstance(data, list):

            return data

    except Exception as e:

        print("Load API error:", e)

    save_apis(DEFAULT_APIS)

    return DEFAULT_APIS.copy()


apis = load_apis()


# ============================================================
# MENU
# ============================================================

def main_menu():

    keyboard = types.ReplyKeyboardMarkup(
        resize_keyboard=True
    )

    keyboard.row(
        "🤖 AI CHAT",
        "👤 PROFILE"
    )

    keyboard.row(
        "📊 STATS",
        "ℹ️ ABOUT"
    )

    keyboard.row(
        "🛠 SUPPORT"
    )

    return keyboard


# ============================================================
# START
# ============================================================

@bot.message_handler(commands=["start"])
def start(message):

    with data_lock:
        users.add(message.from_user.id)

    name = (
        message.from_user.first_name
        or "Friend"
    )

    text = f"""
<b>🤖 MULTI AI ASSISTANT</b>

স্বাগতম <b>{name}</b> 👋

আমি একাধিক AI API ব্যবহার করে
দ্রুত উত্তর দেওয়ার জন্য তৈরি।

━━━━━━━━━━━━━━━━━━

⚡ 7 AI API
🚀 Parallel Request
🥇 First Valid Response
🔄 Automatic Fallback
🛡 Error Handling

━━━━━━━━━━━━━━━━━━

<b>🤖 AI CHAT</b> চাপ দিয়ে প্রশ্ন করুন।
"""

    bot.send_message(
        message.chat.id,
        text,
        reply_markup=main_menu()
    )


# ============================================================
# AI CHAT BUTTON
# ============================================================

@bot.message_handler(
    func=lambda m: m.text == "🤖 AI CHAT"
)
def ai_chat(message):

    bot.send_message(
        message.chat.id,
        """
<b>🤖 AI CHAT MODE</b>

আপনার প্রশ্ন লিখে পাঠান।

উদাহরণ:

<code>বাংলাদেশের রাজধানী কী?</code>

<code>একটা সুন্দর ক্যাপশন লিখে দাও</code>

<code>Python কী?</code>

/cancel → Main Menu
""",
        reply_markup=types.ReplyKeyboardRemove()
    )


# ============================================================
# CANCEL
# ============================================================

@bot.message_handler(commands=["cancel"])
def cancel(message):

    bot.send_message(
        message.chat.id,
        "🏠 Main Menu",
        reply_markup=main_menu()
    )


# ============================================================
# PROFILE
# ============================================================

@bot.message_handler(
    func=lambda m: m.text == "👤 PROFILE"
)
def profile(message):

    user = message.from_user

    username = (
        "@" + user.username
        if user.username
        else "Not Set"
    )

    with data_lock:
        total_users = len(users)

    text = f"""
<b>👤 PROFILE</b>

━━━━━━━━━━━━━━━━━━

🆔 ID:
<code>{user.id}</code>

👤 Name:
<b>{user.first_name}</b>

🔗 Username:
<b>{username}</b>

👥 Total Users:
<b>{total_users}</b>
"""

    bot.send_message(
        message.chat.id,
        text,
        reply_markup=main_menu()
    )


# ============================================================
# STATS
# ============================================================

@bot.message_handler(
    func=lambda m: m.text == "📊 STATS"
)
def stats_button(message):

    with data_lock:
        total_users = len(users)

    text = f"""
<b>📊 BOT STATISTICS</b>

━━━━━━━━━━━━━━━━━━

👥 Users:
<b>{total_users}</b>

💬 Messages:
<b>{stats["messages"]}</b>

✅ Successful:
<b>{stats["success"]}</b>

❌ Failed:
<b>{stats["failed"]}</b>

📡 API Requests:
<b>{stats["api_requests"]}</b>

🟢 Status:
<b>ONLINE</b>
"""

    bot.send_message(
        message.chat.id,
        text,
        reply_markup=main_menu()
    )


# ============================================================
# ABOUT
# ============================================================

@bot.message_handler(
    func=lambda m: m.text == "ℹ️ ABOUT"
)
def about(message):

    bot.send_message(
        message.chat.id,
        """
<b>ℹ️ ABOUT BOT</b>

এই bot একাধিক AI API-তে
একই সময়ে request পাঠায়।

যে API আগে valid response দেয়,
শুধু সেই উত্তরটি user-কে পাঠানো হয়।

বাকি response ignore করা হয়।
""",
        reply_markup=main_menu()
    )


# ============================================================
# SUPPORT
# ============================================================

@bot.message_handler(
    func=lambda m: m.text == "🛠 SUPPORT"
)
def support(message):

    bot.send_message(
        message.chat.id,
        """
<b>🛠 SUPPORT</b>

সমস্যা হলে Admin-এর সাথে যোগাযোগ করুন।

👨‍💻 Admin:
@YOUR_USERNAME
""",
        reply_markup=main_menu()
    )


# ============================================================
# IDENTITY
# ============================================================

def is_identity_question(text):

    text = text.lower().strip()

    keywords = [
        "তোমাকে কে বানিয়েছে",
        "তোরে কে বানাইছে",
        "কে তোমাকে বানিয়েছে",
        "কে বানিয়েছে তোমাকে",
        "তোমারে কে বানাইছে",
        "who made you",
        "who created you",
        "who built you"
    ]

    for keyword in keywords:

        if keyword in text:
            return True

    return False


def identity_answer():

    return """
আমি একজন AI।

আমাকে তৈরি করেছে তনময় আহমেদ স্যার।
স্যার একজন Cyber Security Specialist।

আমি AMCA Cyber-এর একজন সহকারী AI।
""".strip()


# ============================================================
# RESPONSE EXTRACTOR
# ============================================================

def extract_response(data):

    if isinstance(data, str):

        text = data.strip()

        if text:
            return text

        return None

    if not isinstance(data, dict):
        return None

    fields = [
        "response",
        "message",
        "answer",
        "result",
        "content",
        "text"
    ]

    for field in fields:

        value = data.get(field)

        if isinstance(value, str):

            value = value.strip()

            if value:
                return value

    # Nested data support
    nested = data.get("data")

    if isinstance(nested, dict):

        for field in fields:

            value = nested.get(field)

            if isinstance(value, str):

                value = value.strip()

                if value:
                    return value

    return None


# ============================================================
# CLEAN RESPONSE
# ============================================================

def clean_response(text):

    if not text:
        return None

    text = text.strip()

    # Remove reasoning block
    if "<think>" in text:

        if "</think>" in text:

            try:

                text = text.split(
                    "</think>",
                    1
                )[1]

            except Exception:
                pass

    text = text.strip()

    if not text:
        return None

    return text


# ============================================================
# API REQUEST
# ============================================================

def call_api(api, question):

    name = api.get(
        "name",
        "Unknown API"
    )

    url = api.get("url")

    if not url:
        return None

    try:

        params = {
            "q": question
        }

        prompt = api.get(
            "prompt",
            ""
        )

        if prompt:

            params["prompt"] = prompt

        with data_lock:
            stats["api_requests"] += 1

        start_time = time.perf_counter()

        response = requests.get(
            url,
            params=params,
            timeout=API_TIMEOUT,
            headers={
                "User-Agent":
                "Mozilla/5.0 MultiAI-Telegram-Bot"
            }
        )

        elapsed = (
            time.perf_counter()
            - start_time
        )

        if response.status_code != 200:

            print(
                f"[{name}] "
                f"HTTP {response.status_code} "
                f"{elapsed:.2f}s"
            )

            return None

        try:

            data = response.json()

        except Exception:

            data = response.text

        answer = extract_response(data)

        answer = clean_response(answer)

        if not answer:
            return None

        print(
            f"[SUCCESS] "
            f"{name} "
            f"{elapsed:.2f}s"
        )

        return {
            "api": name,
            "answer": answer,
            "time": elapsed
        }

    except requests.exceptions.Timeout:

        print(
            f"[TIMEOUT] {name}"
        )

    except requests.exceptions.RequestException as e:

        print(
            f"[REQUEST ERROR] "
            f"{name}: {e}"
        )

    except Exception as e:

        print(
            f"[ERROR] "
            f"{name}: {e}"
        )

    return None


# ============================================================
# PARALLEL FIRST RESPONSE
# ============================================================

def ask_ai(question, callback):

    enabled_apis = [
        api
        for api in apis
        if api.get(
            "enabled",
            True
        )
    ]

    if not enabled_apis:

        return False

    winner_lock = threading.Lock()

    winner_found = False

    executor = ThreadPoolExecutor(
        max_workers=min(
            MAX_WORKERS,
            len(enabled_apis)
        )
    )

    futures = []

    try:

        for api in enabled_apis:

            future = executor.submit(
                call_api,
                api,
                question
            )

            futures.append(future)

        for future in as_completed(
            futures
        ):

            try:

                result = future.result()

            except Exception as e:

                print(
                    "Future error:",
                    e
                )

                continue

            if not result:
                continue

            with winner_lock:

                if winner_found:
                    continue

                winner_found = True

            # FIRST VALID RESPONSE
            callback(result)

            # অন্য pending task cancel
            for other in futures:

                if other != future:

                    other.cancel()

            break

    finally:

        # Running requests শেষ হওয়ার অপেক্ষা না করে
        # executor shutdown করা হচ্ছে।
        try:

            executor.shutdown(
                wait=False,
                cancel_futures=True
            )

        except TypeError:

            executor.shutdown(
                wait=False
            )

    return winner_found


# ============================================================
# SEND ANSWER
# ============================================================

def send_answer(
    chat_id,
    result
):

    api_name = result["api"]

    answer = result["answer"]

    elapsed = result["time"]

    header = (
        f"🤖 <b>{api_name}</b>\n"
        f"⚡ <b>{elapsed:.2f}s</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
    )

    text = header + answer

    # Telegram limit
    if len(text) <= 4000:

        bot.send_message(
            chat_id,
            text
        )

        return

    # Long response
    start = 0

    while start < len(text):

        chunk = text[
            start:start + 4000
        ]

        bot.send_message(
            chat_id,
            chunk
        )

        start += 4000


# ============================================================
# USER MESSAGE
# ============================================================

@bot.message_handler(
    content_types=["text"]
)
def user_message(message):

    uid = message.from_user.id

    # Menu buttons ignore
    if message.text in [
        "🤖 AI CHAT",
        "👤 PROFILE",
        "📊 STATS",
        "ℹ️ ABOUT",
        "🛠 SUPPORT"
    ]:
        return

    # Commands ignore
    if message.text.startswith("/"):
        return

    # Blocked
    if uid in blocked_users:

        bot.send_message(
            message.chat.id,
            "🚫 আপনি এই bot ব্যবহার করতে পারবেন না।"
        )

        return

    question = message.text.strip()

    if not question:
        return

    with data_lock:

        users.add(uid)

        stats["messages"] += 1

    # Fixed identity answer
    if is_identity_question(
        question
    ):

        bot.send_message(
            message.chat.id,
            identity_answer()
        )

        with data_lock:
            stats["success"] += 1

        return

    chat_id = message.chat.id

    # Typing
    try:

        bot.send_chat_action(
            chat_id,
            "typing"
        )

    except Exception:
        pass

    waiting = bot.send_message(
        chat_id,
        "⚡ <b>AI processing...</b>"
    )

    response_sent = False

    response_lock = threading.Lock()

    def first_response(result):

        nonlocal response_sent

        with response_lock:

            if response_sent:
                return

            response_sent = True

        try:

            bot.delete_message(
                chat_id,
                waiting.message_id
            )

        except Exception:
            pass

        send_answer(
            chat_id,
            result
        )

    success = ask_ai(
        question,
        first_response
    )

    if success:

        with data_lock:
            stats["success"] += 1

    else:

        with data_lock:
            stats["failed"] += 1

        try:

            bot.delete_message(
                chat_id,
                waiting.message_id
            )

        except Exception:
            pass

        bot.send_message(
            chat_id,
            """
❌ <b>AI response পাওয়া যায়নি।</b>

সব enabled API হয় unavailable,
নয়তো timeout করেছে।

কিছুক্ষণ পরে আবার চেষ্টা করুন।
"""
        )


# ============================================================
# ADMIN CHECK
# ============================================================

def is_admin(message):

    return (
        message.from_user.id
        == ADMIN_ID
    )


# ============================================================
# ADMIN PANEL
# ============================================================

@bot.message_handler(
    commands=["admin"]
)
def admin_panel(message):

    if not is_admin(message):

        bot.reply_to(
            message,
            "❌ Access Denied."
        )

        return

    keyboard = types.InlineKeyboardMarkup()

    keyboard.row(
        types.InlineKeyboardButton(
            "📋 API List",
            callback_data="admin_api_list"
        )
    )

    keyboard.row(
        types.InlineKeyboardButton(
            "➕ Add API",
            callback_data="admin_add"
        )
    )

    keyboard.row(
        types.InlineKeyboardButton(
            "📊 Statistics",
            callback_data="admin_stats"
        )
    )

    keyboard.row(
        types.InlineKeyboardButton(
            "🔄 Reload",
            callback_data="admin_reload"
        )
    )

    text = """
<b>🛠 ADMIN PANEL</b>

━━━━━━━━━━━━━━━━━━

API Management

➕ Add API
🗑 Delete API
🟢 Enable / Disable
✏️ Set Prompt
📋 API List
📊 Statistics

━━━━━━━━━━━━━━━━━━

Commands:

<code>/addapi</code>
<code>/delapi NAME</code>
<code>/toggle NAME</code>
<code>/setprompt NAME TEXT</code>
<code>/listapi</code>
"""

    bot.send_message(
        message.chat.id,
        text,
        reply_markup=keyboard
    )


# ============================================================
# API LIST
# ============================================================

@bot.message_handler(
    commands=["listapi"]
)
def list_api(message):

    if not is_admin(message):
        return

    lines = [
        "<b>📋 API LIST</b>",
        ""
    ]

    for number, api in enumerate(
        apis,
        1
    ):

        status = (
            "🟢 ON"
            if api.get(
                "enabled",
                True
            )
            else "🔴 OFF"
        )

        lines.append(
            f"{number}. "
            f"<b>{api['name']}</b> "
            f"{status}"
        )

    bot.send_message(
        message.chat.id,
        "\n".join(lines)
    )


# ============================================================
# ADD API HELP
# ============================================================

@bot.message_handler(
    commands=["addapi"]
)
def add_api_help(message):

    if not is_admin(message):
        return

    bot.send_message(
        message.chat.id,
        """
<b>➕ ADD API</b>

Format:

<code>/addapi Name | URL | Prompt</code>

Example:

<code>/addapi MyAI | https://example.com/api | be friendly</code>

Prompt না থাকলে:

<code>/addapi MyAI | https://example.com/api |</code>
"""
    )


# ============================================================
# ADD API PROCESS
# ============================================================

@bot.message_handler(
    func=lambda m:
    m.text.startswith("/addapi ")
)
def add_api_process(message):

    global apis

    if not is_admin(message):
        return

    raw = message.text[
        len("/addapi "):
    ]

    parts = [
        item.strip()
        for item in raw.split("|")
    ]

    if len(parts) < 2:

        bot.reply_to(
            message,
            "❌ Format ভুল।"
        )

        return

    name = parts[0]

    url = parts[1]

    prompt = (
        parts[2]
        if len(parts) >= 3
        else ""
    )

    if not name or not url:

        bot.reply_to(
            message,
            "❌ Name এবং URL প্রয়োজন।"
        )

        return

    apis.append(
        {
            "name": name,
            "url": url,
            "enabled": True,
            "prompt": prompt
        }
    )

    save_apis(apis)

    bot.reply_to(
        message,
        f"""
✅ <b>API Added</b>

Name:
<b>{name}</b>

Status:
🟢 ON
"""
    )


# ============================================================
# DELETE API
# ============================================================

@bot.message_handler(
    func=lambda m:
    m.text.startswith("/delapi ")
)
def delete_api(message):

    global apis

    if not is_admin(message):
        return

    name = message.text[
        len("/delapi "):
    ].strip()

    if not name:

        bot.reply_to(
            message,
            "❌ API name দিন।"
        )

        return

    old_count = len(apis)

    apis = [
        api
        for api in apis
        if api.get(
            "name",
            ""
        ).lower()
        != name.lower()
    ]

    if len(apis) == old_count:

        bot.reply_to(
            message,
            "❌ API পাওয়া যায়নি।"
        )

        return

    save_apis(apis)

    bot.reply_to(
        message,
        f"🗑️ <b>{name}</b> deleted."
    )


# ============================================================
# TOGGLE API
# ============================================================

@bot.message_handler(
    func=lambda m:
    m.text.startswith("/toggle ")
)
def toggle_api(message):

    if not is_admin(message):
        return

    name = message.text[
        len("/toggle "):
    ].strip()

    for api in apis:

        if api.get(
            "name",
            ""
        ).lower() == name.lower():

            api["enabled"] = not api.get(
                "enabled",
                True
            )

            save_apis(apis)

            status = (
                "🟢 ENABLED"
                if api["enabled"]
                else "🔴 DISABLED"
            )

            bot.reply_to(
                message,
                f"""
<b>{api['name']}</b>

Status:
{status}
"""
            )

            return

    bot.reply_to(
        message,
        "❌ API পাওয়া যায়নি।"
    )


# ============================================================
# SET PROMPT
# ============================================================

@bot.message_handler(
    func=lambda m:
    m.text.startswith("/setprompt ")
)
def set_prompt(message):

    if not is_admin(message):
        return

    raw = message.text[
        len("/setprompt "):
    ]

    parts = raw.split(
        " ",
        1
    )

    if len(parts) < 2:

        bot.reply_to(
            message,
            "<code>/setprompt NAME PROMPT</code>"
        )

        return

    name = parts[0]

    prompt = parts[1]

    for api in apis:

        if api.get(
            "name",
            ""
        ).lower() == name.lower():

            api["prompt"] = prompt

            save_apis(apis)

            bot.reply_to(
                message,
                f"""
✅ Prompt updated.

API:
<b>{api['name']}</b>
"""
            )

            return

    bot.reply_to(
        message,
        "❌ API পাওয়া যায়নি।"
    )


# ============================================================
# ADMIN CALLBACK
# ============================================================

@bot.callback_query_handler(
    func=lambda call: True
)
def admin_callback(call):

    if call.from_user.id != ADMIN_ID:

        bot.answer_callback_query(
            call.id,
            "❌ Access Denied"
        )

        return

    if call.data == "admin_api_list":

        lines = [
            "<b>📋 API LIST</b>",
            ""
        ]

        for number, api in enumerate(
            apis,
            1
        ):

            status = (
                "🟢"
                if api.get(
                    "enabled",
                    True
                )
                else "🔴"
            )

            lines.append(
                f"{number}. "
                f"{status} "
                f"<b>{api['name']}</b>"
            )

        bot.answer_callback_query(
            call.id
        )

        bot.send_message(
            call.message.chat.id,
            "\n".join(lines)
        )

    elif call.data == "admin_add":

        bot.answer_callback_query(
            call.id
        )

        bot.send_message(
            call.message.chat.id,
            """
<b>➕ ADD API</b>

Format:

<code>/addapi Name | URL | Prompt</code>

Example:

<code>/addapi MyAI | https://example.com/api | be friendly</code>
"""
        )

    elif call.data == "admin_stats":

        with data_lock:

            total_users = len(users)

            messages = stats[
                "messages"
            ]

            success = stats[
                "success"
            ]

            failed = stats[
                "failed"
            ]

            api_requests = stats[
                "api_requests"
            ]

        text = f"""
<b>📊 ADMIN STATISTICS</b>

━━━━━━━━━━━━━━━━━━

👥 Users:
<b>{total_users}</b>

💬 Messages:
<b>{messages}</b>

✅ Success:
<b>{success}</b>

❌ Failed:
<b>{failed}</b>

📡 API Requests:
<b>{api_requests}</b>
"""

        bot.answer_callback_query(
            call.id
        )

        bot.send_message(
            call.message.chat.id,
            text
        )

    elif call.data == "admin_reload":

        global_apis_reload()

        bot.answer_callback_query(
            call.id,
            "🔄 APIs reloaded"
        )


# ============================================================
# RELOAD API
# ============================================================

def global_apis_reload():

    global apis

    apis = load_apis()

    print(
        "APIs reloaded:",
        len(apis)
    )


# ============================================================
# BLOCK
# ============================================================

@bot.message_handler(
    commands=["block"]
)
def block_user(message):

    if not is_admin(message):
        return

    parts = message.text.split()

    if len(parts) != 2:

        bot.reply_to(
            message,
            "<code>/block USER_ID</code>"
        )

        return

    try:

        user_id = int(parts[1])

        blocked_users.add(
            user_id
        )

        bot.reply_to(
            message,
            f"🚫 <code>{user_id}</code> blocked."
        )

    except ValueError:

        bot.reply_to(
            message,
            "❌ Invalid User ID."
        )


# ============================================================
# UNBLOCK
# ============================================================

@bot.message_handler(
    commands=["unblock"]
)
def unblock_user(message):

    if not is_admin(message):
        return

    parts = message.text.split()

    if len(parts) != 2:

        bot.reply_to(
            message,
            "<code>/unblock USER_ID</code>"
        )

        return

    try:

        user_id = int(parts[1])

        blocked_users.discard(
            user_id
        )

        bot.reply_to(
            message,
            f"✅ <code>{user_id}</code> unblocked."
        )

    except ValueError:

        bot.reply_to(
            message,
            "❌ Invalid User ID."
        )


# ============================================================
# RUN
# ============================================================

def run_bot():

    print()
    print("=" * 50)
    print("       MULTI AI TELEGRAM BOT")
    print("=" * 50)
    print(
        "Loaded APIs :",
        len(apis)
    )
    print(
        "Mode        : PARALLEL"
    )
    print(
        "Reply       : FIRST VALID ONLY"
    )
    print(
        "Timeout     :",
        API_TIMEOUT,
        "seconds"
    )
    print(
        "Status      : ONLINE"
    )
    print("=" * 50)
    print()

    while True:

        try:

            bot.infinity_polling(
                timeout=30,
                long_polling_timeout=30,
                skip_pending=True
            )

        except KeyboardInterrupt:

            print(
                "Bot stopped."
            )

            break

        except Exception as e:

            print(
                "[BOT ERROR]",
                e
            )

            print(
                "Restarting..."
            )

            time.sleep(5)


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    run_bot()