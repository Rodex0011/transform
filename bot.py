from config import Config
import os, certifi
from pyrogram import Client, errors
import telebot
from telebot import types
import asyncio
import threading
from backend import app # تأكد أن هذا الملف موجود ويحتوي على GETuser و ADDuser
from db import database # تأكد أن هذا الملف موجود وتم تحديثه كما في الخطوة 1
import random
import string

# تهيئة قاعدة البيانات وتطبيق الباك إند
DB = database()
App = app()

# تأكد من مسار شهادات SSL (ضروري لبعض الأنظمة)
os.environ['SSL_CERT_FILE'] = certifi.where()

# جلب الإعدادات من ملف Config
api_id = Config.APP_ID
api_hash = Config.API_HASH
TELEGRAM_TOKEN = Config.TG_BOT_TOKEN
OWNER_ID = Config.OWNER_ID # معرف المالك تم تحديده في config.py

# تهيئة بوت التيليجرام
bot = telebot.TeleBot(TELEGRAM_TOKEN, threaded=False, num_threads=55, skip_pending=True)

# قاموس لتخزين حالة المستخدمين للتحقق من كلمة المرور أو إدخالها
user_states = {} # {chat_id: "waiting_for_password" / "waiting_for_new_user_id" / "waiting_for_new_user_password"}
session_data = {} # {chat_id: {"new_user_id": ..., "target_add_count": ...}}

# --- وظائف مساعدة ---
def generate_password(length=8):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for i in range(length))

@bot.message_handler(commands=['start'])
def handle_start(message):
    chat_id = message.chat.id
    if chat_id == OWNER_ID:
        show_owner_main_menu(chat_id)
    else:
        if DB.is_user_banned(chat_id):
            bot.send_message(chat_id, "❌ **عذراً، لا يمكنك استخدام البوت. لقد تم حظرك.**", parse_mode="HTML")
        elif not DB.is_user_authorized(chat_id):
            msg = bot.send_message(chat_id, "👋 **مرحباً بك! يرجى إدخال كلمة المرور للوصول إلى البوت:**", parse_mode="HTML")
            user_states[chat_id] = "waiting_for_password"
            bot.register_next_step_handler(msg, verify_password)
        else:
            show_user_main_menu(chat_id)

def verify_password(message):
    chat_id = message.chat.id
    if user_states.get(chat_id) == "waiting_for_password":
        entered_password = message.text
        stored_password = DB.get_user_password(chat_id)

        if stored_password and entered_password == stored_password:
            bot.send_message(chat_id, "✅ **تم تسجيل الدخول بنجاح!**", parse_mode="HTML")
            user_states.pop(chat_id, None)
            show_user_main_menu(chat_id)
        else:
            msg = bot.send_message(chat_id, "❌ **كلمة المرور غير صحيحة. يرجى المحاولة مرة أخرى.**", parse_mode="HTML")
            bot.register_next_step_handler(msg, verify_password)
    else:
        handle_start(message)

def show_owner_main_menu(chat_id):
    transfer_members_btn = types.InlineKeyboardButton("نقل اعضاء 👤😇", callback_data="a1")
    add_account_btn = types.InlineKeyboardButton("اضافة حساب 🛎", callback_data="AddAccount")
    my_accounts_btn = types.InlineKeyboardButton("اكواد حساباتي 🖲", callback_data="Accounts")
    delete_my_account_btn = types.InlineKeyboardButton("حذف حساب من حساباتي 🗑️", callback_data="delete_my_account")
    view_account_status_btn = types.InlineKeyboardButton("عرض حالة الحسابات 📈", callback_data="view_account_status") # New button
    set_target_add_count_btn = types.InlineKeyboardButton("تحديد عدد الأعضاء للنقل 🎯", callback_data="set_target_add_count") # New button
    reset_account_counters_btn = types.InlineKeyboardButton("إعادة تعيين عداد الحسابات 🔄", callback_data="reset_account_counters") # New button

    add_new_user_btn = types.InlineKeyboardButton("اضافة مستخدم جديد ➕", callback_data="owner_add_user")
    manage_users_btn = types.InlineKeyboardButton("ادارة المستخدمين 🛠", callback_data="owner_manage_users")

    inline = types.InlineKeyboardMarkup(keyboard=[
        [transfer_members_btn],
        [add_account_btn],
        [my_accounts_btn],
        [delete_my_account_btn],
        [view_account_status_btn], # New button
        [set_target_add_count_btn], # New button
        [reset_account_counters_btn], # New button
        [add_new_user_btn],
        [manage_users_btn]
    ])
    bot.send_message(
        chat_id,
        """<b>مرحباً بك أيها المالك 👋

في لوحة التحكم الخاصة بالبوت 🔥
يمكنك التحكم الكامل بالمستخدمين والعمليات ☄

Developer 🤖: @XCODE000\n
Chaanal  🔗: @l_zor_l
</b>""",
        reply_markup=inline,
        parse_mode="HTML"
    )

def show_user_main_menu(chat_id):
    transfer_members_btn = types.InlineKeyboardButton("نقل اعضاء 👤😇", callback_data="a1")
    add_account_btn = types.InlineKeyboardButton("اضافه حساب 🛎", callback_data="AddAccount")
    my_accounts_btn = types.InlineKeyboardButton("اكواد حساباتي 🖲", callback_data="Accounts")
    delete_my_account_btn = types.InlineKeyboardButton("حذف حساب من حساباتي 🗑️", callback_data="delete_my_account")
    view_account_status_btn = types.InlineKeyboardButton("عرض حالة الحسابات 📈", callback_data="view_account_status") # New button
    set_target_add_count_btn = types.InlineKeyboardButton("تحديد عدد الأعضاء للنقل 🎯", callback_data="set_target_add_count") # New button
    reset_account_counters_btn = types.InlineKeyboardButton("إعادة تعيين عداد الحسابات 🔄", callback_data="reset_account_counters") # New button


    inline = types.InlineKeyboardMarkup(keyboard=[
        [transfer_members_btn],
        [add_account_btn],
        [my_accounts_btn],
        [delete_my_account_btn],
        [view_account_status_btn], # New button
        [set_target_add_count_btn], # New button
        [reset_account_counters_btn] # New button
    ])
    bot.send_message(
        chat_id,
        """<b>مرحباً بك 👋

في بوت نقل الاعضاء 🔥
يمكنك نقل أعضاء لجروبك 🛎
من أي جروب عام ☄

Developer 🤖: @XCODE000\n
Chaanal  🔗: @l_zor_l
</b>""",
        reply_markup=inline,
        parse_mode="HTML"
    )

@bot.callback_query_handler(lambda call: True)
def handle_callbacks(call):
    chat_id = call.message.chat.id
    message_id = call.message.message_id

    if call.data == "back_to_main_menu":
        bot.delete_message(chat_id, message_id)
        if chat_id == OWNER_ID:
            show_owner_main_menu(chat_id)
        else:
            show_user_main_menu(chat_id)
        return

    # Owner specific functions
    if chat_id == OWNER_ID:
        if call.data == "owner_add_user":
            msg = bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text="<b>أرسل معرف التيليجرام (ID) للمستخدم الجديد:</b>",
                parse_mode="HTML"
            )
            user_states[chat_id] = "waiting_for_new_user_id"
            bot.register_next_step_handler(msg, get_new_user_id_for_auth)
            return
        elif call.data == "owner_manage_users":
            list_authorized_users(chat_id, message_id)
            return
        elif call.data.startswith("owner_select_user:"):
            target_user_id = int(call.data.split(":")[1])
            display_user_management_options(chat_id, message_id, target_user_id)
            return
        elif call.data.startswith("owner_ban_user:"):
            target_user_id = int(call.data.split(":")[1])
            DB.ban_user(target_user_id)
            bot.answer_callback_query(call.id, f"تم حظر المستخدم {target_user_id}")
            display_user_management_options(chat_id, message_id, target_user_id)
            return
        elif call.data.startswith("owner_unban_user:"):
            target_user_id = int(call.data.split(":")[1])
            DB.unban_user(target_user_id)
            bot.answer_callback_query(call.id, f"تم إلغاء حظر المستخدم {target_user_id}")
            display_user_management_options(chat_id, message_id, target_user_id)
            return
        elif call.data.startswith("owner_confirm_delete_user:"):
            target_user_id = int(call.data.split(":")[1])
            DB.delete_user_data(target_user_id)
            bot.answer_callback_query(call.id, f"تم حذف بيانات المستخدم {target_user_id} بالكامل.")
            list_authorized_users(chat_id, message_id)
            return
        elif call.data.startswith("owner_delete_user:"):
            target_user_id = int(call.data.split(":")[1])
            confirm_delete_keyboard = types.InlineKeyboardMarkup(keyboard=[
                [types.InlineKeyboardButton("نعم، احذف ⚠️", callback_data=f"owner_confirm_delete_user:{target_user_id}")],
                [types.InlineKeyboardButton("إلغاء", callback_data=f"owner_select_user:{target_user_id}")]
            ])
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=f"<b>هل أنت متأكد أنك تريد حذف المستخدم {target_user_id} وجميع بياناته؟ هذا الإجراء لا رجعة فيه!</b>",
                reply_markup=confirm_delete_keyboard,
                parse_mode="HTML"
            )
            return
        elif call.data.startswith("owner_view_user_accounts:"):
            target_user_id = int(call.data.split(":")[1])
            num = DB.accounts(target_user_id)
            bot.answer_callback_query(call.id, f"عدد حسابات المستخدم {target_user_id}: {num}", show_alert=True)
            display_user_management_options(chat_id, message_id, target_user_id)
            return
        elif call.data.startswith("owner_delete_specific_account_for_user:"):
            target_user_id = int(call.data.split(":")[1])
            list_user_accounts_for_deletion(chat_id, message_id, target_user_id, is_owner_managing=True)
            return
        elif call.data.startswith("owner_confirm_delete_account_from_user:"):
            parts = call.data.split(":")
            target_user_id = int(parts[1])
            account_id_to_delete = int(parts[2])
            DB.delete_account_by_id(account_id_to_delete)
            bot.answer_callback_query(call.id, f"تم حذف الحساب ID: {account_id_to_delete} للمستخدم {target_user_id}.")
            list_user_accounts_for_deletion(chat_id, message_id, target_user_id, is_owner_managing=True)
            return

    # User (and Owner) functions
    if chat_id == OWNER_ID or (DB.is_user_authorized(chat_id) and not DB.is_user_banned(chat_id)):
        if call.data == "Accounts":
            num = DB.accounts(chat_id)
            back_button = types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")
            inline = types.InlineKeyboardMarkup(keyboard=[[back_button]])
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=f"<b>حساباتك المسجلة بالكامل:</b> <code>{num}</code>",
                reply_markup=inline,
                parse_mode="HTML"
            )
        elif call.data == "AddAccount":
            back_button = types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")
            inline = types.InlineKeyboardMarkup(keyboard=[[back_button]])
            msg = bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text="<b>أرسل الرقم مع رمز الدولة الآن 📞🎩</b>",
                reply_markup=inline,
                parse_mode="HTML"
            )
            bot.register_next_step_handler(msg, AddAccount)
        elif call.data == "a1":
            back_button = types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")
            inline = types.InlineKeyboardMarkup(keyboard=[[back_button]])
            msg = bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text="<b>أرسل رابط الجروب المراد النقل منه 🖲</b>",
                reply_markup=inline,
                parse_mode="HTML"
            )
            bot.register_next_step_handler(msg, statement)
        elif call.data == "delete_my_account":
            list_user_accounts_for_deletion(chat_id, message_id, chat_id)
            return
        elif call.data.startswith("delete_specific_account:"):
            account_id_to_delete = int(call.data.split(":")[1])
            DB.delete_account_by_id(account_id_to_delete)
            bot.answer_callback_query(call.id, "تم حذف الحساب بنجاح ✅")
            list_user_accounts_for_deletion(chat_id, message_id, chat_id)
            return
        elif call.data == "view_account_status": # Handle new button
            display_account_status(chat_id, message_id)
            return
        elif call.data == "set_target_add_count": # Handle new button
            msg = bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text="<b>الرجاء إدخال العدد المستهدف للأعضاء المراد نقلهم:</b>",
                reply_markup=types.InlineKeyboardMarkup([[types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")]]),
                parse_mode="HTML"
            )
            user_states[chat_id] = "waiting_for_target_add_count"
            bot.register_next_step_handler(msg, get_target_add_count)
            return
        elif call.data == "reset_account_counters": # Handle new button
            confirm_reset_keyboard = types.InlineKeyboardMarkup(keyboard=[
                [types.InlineKeyboardButton("نعم، أعد التعيين", callback_data="confirm_reset_account_counters")],
                [types.InlineKeyboardButton("إلغاء", callback_data="back_to_main_menu")]
            ])
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text="<b>هل أنت متأكد أنك تريد إعادة تعيين عداد الأعضاء لجميع حساباتك؟</b>",
                reply_markup=confirm_reset_keyboard,
                parse_mode="HTML"
            )
            return
        elif call.data == "confirm_reset_account_counters":
            # For owner, reset all accounts in DB. For regular user, reset only their own accounts.
            if chat_id == OWNER_ID:
                all_accounts_data = DB.get_session_string_and_id() # (id, session_string, phone_number)
                for acc_id, _, _ in all_accounts_data:
                    DB.reset_added_members_count(acc_id)
            else:
                accounts_to_reset = DB.get_accounts_by_user_id(chat_id) # (id, phone_number, added_members_count)
                for acc_id, _, _ in accounts_to_reset:
                    DB.reset_added_members_count(acc_id)

            bot.answer_callback_query(call.id, "تم إعادة تعيين عداد الأعضاء بنجاح ✅")
            if chat_id == OWNER_ID:
                show_owner_main_menu(chat_id)
            else:
                show_user_main_menu(chat_id)
            return

    else:
        bot.answer_callback_query(call.id, "❌ ليس لديك صلاحية للوصول إلى هذه الوظيفة.", show_alert=True)
        handle_start(call.message)

def get_new_user_id_for_auth(message):
    chat_id = message.chat.id
    try:
        new_user_id = int(message.text)
        
        session_data[chat_id] = {"new_user_id": new_user_id}
        
        msg = bot.send_message(chat_id, "<b>الآن، يرجى إدخال كلمة المرور للمستخدم الجديد:</b>", parse_mode="HTML")
        user_states[chat_id] = "waiting_for_new_user_password"
        bot.register_next_step_handler(msg, add_new_user_with_password)
    except ValueError:
        bot.send_message(chat_id, "❌ **معرف المستخدم غير صالح. يرجى إرسال رقم ID فقط.**")
        show_owner_main_menu(chat_id)

def add_new_user_with_password(message):
    chat_id = message.chat.id
    if user_states.get(chat_id) == "waiting_for_new_user_password":
        new_password = message.text
        user_info = session_data.get(chat_id)
        if user_info:
            new_user_id = user_info["new_user_id"]
            
            actual_username = None
            try:
                member = bot.get_chat_member(new_user_id, new_user_id)
                if member.user and member.user.username:
                    actual_username = member.user.username
            except Exception as e:
                print(f"Could not get username for {new_user_id}: {e}")

            if DB.add_authorized_user(new_user_id, new_password, actual_username):
                bot.send_message(chat_id, f"✅ **تم إضافة المستخدم {new_user_id} بنجاح.**\n**اسم المستخدم:** `{actual_username if actual_username else 'غير متاح'}`\n**كلمة المرور المحددة:** <code>{new_password}</code>", parse_mode="HTML")
                try:
                    bot.send_message(new_user_id, f"🎉 **مرحباً بك! لقد تم منحك صلاحية الوصول إلى البوت.**\n**كلمة المرور الخاصة بك هي:** <code>{new_password}</code>", parse_mode="HTML")
                except Exception as e:
                    bot.send_message(chat_id, f"⚠️ **لم أتمكن من إرسال كلمة المرور للمستخدم {new_user_id}. تأكد أنهم بدأوا البوت على الأقل مرة واحدة.**\n**الخطأ:** <code>{e}</code>", parse_mode="HTML")
            else:
                bot.send_message(chat_id, "❌ **حدث خطأ أثناء إضافة المستخدم.**")
            session_data.pop(chat_id, None)
        user_states.pop(chat_id, None)
    show_owner_main_menu(chat_id)

def list_authorized_users(chat_id, message_id):
    users = DB.get_all_authorized_users()
    if not users:
        text = "لا يوجد مستخدمون مصرح لهم بعد."
        keyboard = types.InlineKeyboardMarkup(keyboard=[
            [types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")]
        ])
    else:
        text = "<b>قائمة المستخدمين المصرح لهم:</b>\n\n"
        keyboard_buttons = []
        for user_id, username, is_banned in users:
            status = "❌ محظور" if is_banned else "✅ نشط"
            display_name = f"@{username}" if username else f"ID: {user_id}"
            btn_text = f"👤 {display_name} - {status}"
            keyboard_buttons.append([types.InlineKeyboardButton(btn_text, callback_data=f"owner_select_user:{user_id}")])
        keyboard_buttons.append([types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")])
        keyboard = types.InlineKeyboardMarkup(keyboard=keyboard_buttons)

    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )

def display_user_management_options(chat_id, message_id, target_user_id):
    username = None
    is_banned = DB.is_user_banned(target_user_id)

    users_data = DB.get_all_authorized_users()
    for user_id_db, uname_db, _ in users_data:
        if user_id_db == target_user_id:
            username = uname_db
            break
    
    display_username_text = f"@{username}" if username else f"ID: {target_user_id}"

    status_text = "محظور" if is_banned else "غير محظور"
    text = (f"<b>إدارة المستخدم:</b> <code>{display_username_text}</code> (ID: <code>{target_user_id}</code>)\n"
            f"<b>الحالة:</b> {status_text}")

    ban_unban_button = types.InlineKeyboardButton(
        "إلغاء الحظر ✅" if is_banned else "حظر 🚫",
        callback_data=f"owner_unban_user:{target_user_id}" if is_banned else f"owner_ban_user:{target_user_id}"
    )
    delete_button = types.InlineKeyboardButton("حذف المستخدم 🗑️", callback_data=f"owner_delete_user:{target_user_id}")
    view_accounts_button = types.InlineKeyboardButton("عرض عدد حساباته 📊", callback_data=f"owner_view_user_accounts:{target_user_id}")
    delete_user_accounts_specific_btn = types.InlineKeyboardButton("حذف حساب معين له 🧹", callback_data=f"owner_delete_specific_account_for_user:{target_user_id}")
    back_button = types.InlineKeyboardButton("رجوع ↩️", callback_data="owner_manage_users")

    inline = types.InlineKeyboardMarkup(keyboard=[
        [ban_unban_button],
        [view_accounts_button],
        [delete_user_accounts_specific_btn],
        [delete_button],
        [back_button]
    ])
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text=text,
        reply_markup=inline,
        parse_mode="HTML"
    )

def list_user_accounts_for_deletion(chat_id, message_id, target_user_id, is_owner_managing=False):
    accounts = DB.get_accounts_by_user_id(target_user_id)
    if not accounts:
        text = "لا توجد حسابات مسجلة لهذا المستخدم."
        if is_owner_managing:
            back_callback = f"owner_select_user:{target_user_id}"
        else:
            back_callback = "back_to_main_menu"
        keyboard = types.InlineKeyboardMarkup(keyboard=[
            [types.InlineKeyboardButton("رجوع ↩️", callback_data=back_callback)]
        ])
    else:
        text = "<b>اختر الحساب الذي تريد حذفه:</b>\n\n"
        keyboard_buttons = []
        for acc_id, acc_name, _ in accounts: # Note: _ for added_members_count, not used here
            if is_owner_managing:
                callback_data = f"owner_confirm_delete_account_from_user:{target_user_id}:{acc_id}"
            else:
                callback_data = f"delete_specific_account:{acc_id}"
            keyboard_buttons.append([types.InlineKeyboardButton(f"حساب {acc_name} (ID: {acc_id})", callback_data=callback_data)])

        if is_owner_managing:
            back_callback = f"owner_select_user:{target_user_id}"
        else:
            back_callback = "back_to_main_menu"

        keyboard_buttons.append([types.InlineKeyboardButton("رجوع ↩️", callback_data=back_callback)])
        keyboard = types.InlineKeyboardMarkup(keyboard=keyboard_buttons)

    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )

def display_account_status(chat_id, message_id):
    """
    Displays the status of all accounts added to the bot, including members added by each.
    If the user is the owner, all accounts are shown. Otherwise, only the user's accounts.
    """
    all_accounts_info = []
    if chat_id == OWNER_ID:
        # For owner, iterate through all accounts to get their status.
        # This requires fetching user_telegram_id for each account.
        all_accounts_raw = DB.get_session_string_and_id() # (id, session_string, phone_number)
        for acc_id, _, phone_number in all_accounts_raw:
            details = DB.get_account_details_by_id(acc_id) # Get all details including added_members_count and user_telegram_id
            if details:
                # details is (id, session_string, phone_number, user_telegram_id, added_members_count)
                # We need (phone_number, added_members_count, user_telegram_id) for the display logic
                all_accounts_info.append((details[2], details[4], details[3]))
    else:
        # For regular users, only show their accounts
        all_accounts_info = DB.get_accounts_by_user_id(chat_id) # Returns (id, phone_number, added_members_count)

    if not all_accounts_info:
        text = "لا توجد حسابات مسجلة لعرض حالتها."
    else:
        text = "<b>حالة الحسابات:</b>\n\n"
        for item in all_accounts_info:
            if chat_id == OWNER_ID:
                # Format for owner: (phone_number, added_count, user_id_of_account)
                phone_number, added_count, user_id_of_account = item
                text += f"📞 <code>{phone_number}</code> (المستخدم: {user_id_of_account}) - أضاف: <code>{added_count}</code> عضو\n"
            else:
                # Format for regular user: (acc_id, phone_number, added_members_count)
                _, phone_number, added_count = item
                text += f"📞 <code>{phone_number}</code> - أضاف: <code>{added_count}</code> عضو\n"
    
    back_button = types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")
    inline = types.InlineKeyboardMarkup(keyboard=[[back_button]])
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text=text,
        reply_markup=inline,
        parse_mode="HTML"
    )

def get_target_add_count(message):
    chat_id = message.chat.id
    if user_states.get(chat_id) == "waiting_for_target_add_count":
        try:
            target_count = int(message.text)
            if target_count <= 0:
                raise ValueError
            session_data[chat_id] = {"target_add_count": target_count}
            bot.send_message(chat_id, f"✅ **تم تحديد العدد المستهدف للنقل:** <code>{target_count}</code> عضو. يمكنك الآن بدء عملية النقل.", parse_mode="HTML")
            user_states.pop(chat_id, None)
            if chat_id == OWNER_ID:
                show_owner_main_menu(chat_id)
            else:
                show_user_main_menu(chat_id)
        except ValueError:
            msg = bot.send_message(chat_id, "❌ **العدد غير صالح. يرجى إدخال رقم صحيح وموجب.**", parse_mode="HTML")
            bot.register_next_step_handler(msg, get_target_add_count)
    else:
        if chat_id == OWNER_ID:
            show_owner_main_menu(chat_id)
        else:
            show_user_main_menu(chat_id)

def statement(message):
    chat_id = message.chat.id
    Fromgrob = message.text
    back_button = types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")
    inline = types.InlineKeyboardMarkup(keyboard=[[back_button]])
    msg = bot.send_message(
        chat_id=chat_id,
        text="<b>أرسل رابط الجروب المراد النقل إليه 🛎</b>",
        reply_markup=inline,
        parse_mode="HTML"
    )
    bot.register_next_step_handler(msg, statement2, Fromgrob)

def statement2(message, Fromgrob):
    chat_id = message.chat.id
    Ingrob = message.text
    bot.send_message(chat_id, "<b>انتظر قليلاً ⏱ جاري فحص الأعضاء في الجروب المصدر...</b>", parse_mode="HTML")

    event = threading.Event()
    users_list = []

    def run_getuser_thread():
        nonlocal users_list
        try:
            users_list = asyncio.run(App.GETuser(Fromgrob, Ingrob))
        except Exception as e:
            print(f"[ERROR in GETuser]: {e}")
            users_list = []
        finally:
            event.set()

    T = threading.Thread(target=run_getuser_thread)
    T.start()
    event.wait()

    if not users_list:
        bot.send_message(chat_id, "❌ **لم يتم العثور على أعضاء في الجروب المصدر أو حدث خطأ أثناء الجلب.**", parse_mode="HTML")
        if chat_id == OWNER_ID:
            show_owner_main_menu(chat_id)
        else:
            show_user_main_menu(chat_id)
        return

    numUser = len(users_list)
    bot.send_message(
        chat_id,
        f"""<b>تم حفظ جميع الأعضاء المتاحين بنجاح ✅</b>

<b>معلومات عملية النقل 🥸😇</b>

<b>الأعضاء المتاحين:</b> <code>{numUser}</code> عضو 😋
<b>النقل من:</b> <code>{Fromgrob}</code> 🎒
<b>النقل إلى:</b> <code>{Ingrob}</code> 🧳
<b>مدة الفحص:</b> 1 ثانية ⏱ (هذه المدة للفحص الأولي، ليست للنقل)

<b>انتظر إلى أن تتم عملية النقل... 🎩</b>""",
        parse_mode="HTML"
    )
    
    # Get target_add_count from session_data if set
    target_add_count = session_data.get(chat_id, {}).get("target_add_count")

    def run_adduser_thread():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            # Pass the target_add_count to ADDuser
            loop.run_until_complete(App.ADDuser(users_list, Ingrob, chat_id, bot, target_add_count))
        except Exception as e:
            print(f"[ERROR in ADDuser outside async]: {e}")
            bot.send_message(chat_id, f"❌ **فشل في عملية النقل الرئيسية:** <code>{e}</code>", parse_mode="HTML")
        finally:
            # Clear target_add_count from session_data after the operation
            if chat_id in session_data and "target_add_count" in session_data[chat_id]:
                del session_data[chat_id]["target_add_count"]
            if chat_id == OWNER_ID:
                show_owner_main_menu(chat_id)
            else:
                show_user_main_menu(chat_id)

    threading.Thread(target=run_adduser_thread).start()

def AddAccount(message):
    chat_id = message.chat.id
    try:
        if "+" in message.text:
            bot.send_message(chat_id, "<b>انتظر جاري الفحص ⏱</b>", parse_mode="HTML")
            _client = Client("::memory::", in_memory=True, api_id=api_id, api_hash=api_hash, lang_code="ar")
            _client.connect()
            SendCode = _client.send_code(message.text)
            back_button = types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")
            inline = types.InlineKeyboardMarkup(keyboard=[[back_button]])
            Mas = bot.send_message(chat_id, "<b>أدخل الرمز المرسل إليك 🔏</b>", reply_markup=inline, parse_mode="HTML")
            bot.register_next_step_handler(Mas, sigin_up, _client, message.text, SendCode.phone_code_hash, message.text, chat_id)
        else:
            bot.send_message(chat_id, "<b>الرقم غير صالح، يرجى الإرسال مع رمز الدولة ✅</b>", parse_mode="HTML")
            show_user_main_menu(chat_id)
    except Exception as e:
        bot.send_message(chat_id, f"<b>حدث خطأ أثناء إضافة الحساب:</b> <code>{e}</code>", parse_mode="HTML")
        show_user_main_menu(chat_id)

def sigin_up(message, _client, phone, hash, name, user_telegram_id):
    chat_id = message.chat.id
    try:
        bot.send_message(chat_id, "<b>انتظر قليلاً ⏱</b>", parse_mode="HTML")
        _client.sign_in(phone, hash, message.text)
        ses = _client.export_session_string()
        DB.AddAcount(ses, name, user_telegram_id)
        bot.send_message(chat_id, "<b>تم تأكيد الحساب بنجاح ✅</b>", parse_mode="HTML")
        try:
            _client.stop()
        except:
            pass
        show_user_main_menu(chat_id)
    except errors.SessionPasswordNeeded:
        back_button = types.InlineKeyboardButton("رجوع ↩️", callback_data="back_to_main_menu")
        inline = types.InlineKeyboardMarkup(keyboard=[[back_button]])
        Mas = bot.send_message(chat_id, "<b>أدخل كلمة المرور الخاصة بحسابك 🔐</b>", reply_markup=inline, parse_mode="HTML")
        bot.register_next_step_handler(Mas, AddPassword, _client, name, user_telegram_id)
    except Exception as e:
        bot.send_message(chat_id, f"<b>حدث خطأ أثناء تسجيل الدخول:</b> <code>{e}</code>", parse_mode="HTML")
        try:
            _client.stop()
        except:
            pass
        show_user_main_menu(chat_id)

def AddPassword(message, _client, name, user_telegram_id):
    chat_id = message.chat.id
    try:
        _client.check_password(message.text)
        ses = _client.export_session_string()
        DB.AddAcount(ses, name, user_telegram_id)
        try:
            _client.stop()
        except:
            pass
        bot.send_message(chat_id, "<b>تم تأكيد الحساب بنجاح ✅</b>", parse_mode="HTML")
        show_user_main_menu(chat_id)
    except Exception as e:
        print(e)
        try:
            _client.stop()
        except:
            pass
        bot.send_message(chat_id, f"<b>حدث خطأ أثناء إدخال كلمة المرور:</b> <code>{e}</code>", parse_mode="HTML")
        show_user_main_menu(chat_id)

bot.infinity_polling(none_stop=True, timeout=15, long_polling_timeout=15)