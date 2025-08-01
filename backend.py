# backend.py
from config import Config
from db import database
import random, threading, asyncio
from pyrogram import Client, errors # استوردنا 'errors' للتعامل مع أخطاء Pyrogram بشكل أفضل

DB = database() # Assuming DB is globally accessible or passed
api_id = Config.APP_ID
api_hash = Config.API_HASH

class app:
    async def ADDuser(self, GrobUsers_to_add, inGRob, chat_id, bot, target_add_count=None): # Added target_add_count
        # تستخدم DB.get_session_string_and_id() لجلب كل الجلسات مع معرفاتها وأرقامها
        all_accounts_data = DB.get_session_string_and_id()
        random.shuffle(all_accounts_data) # Shuffle the list of (id, session_string, phone_number) tuples

        numberMin = 40  # عدد الأعضاء المراد إضافتهم لكل حساب قبل التبديل
        # تحليل رابط المجموعة المستهدفة للحصول على ID/Username
        inGRob_id = inGRob.split("/")[-1]

        if not all_accounts_data:
            bot.send_message(chat_id, "❌ **لا توجد حسابات مسجلة لإضافة الأعضاء.**", parse_mode="HTML")
            return

        total_added_count = 0
        total_failed_count = 0
        successful_users = []
        failed_users = []
        original_users_count = len(GrobUsers_to_add)

        remaining_users = list(GrobUsers_to_add)

        bot.send_message(chat_id, "⏳ **جارٍ بدء عملية إضافة الأعضاء...**", parse_mode="HTML")

        for account_id, session_string, phone_number in all_accounts_data:
            added_this_session = 0
            if not remaining_users or (target_add_count is not None and total_added_count >= target_add_count):
                break

            try:
                async with Client(
                    f"::memory::{session_string[:5]}",
                    api_id,
                    api_hash,
                    no_updates=True,
                    in_memory=True,
                    lang_code="ar",
                    session_string=session_string
                ) as app_client:
                    try:
                        await app_client.join_chat(inGRob_id)
                    except errors.UserAlreadyParticipant:
                        print(f"[ADDuser INFO]: Account already in destination chat {inGRob_id}.")
                    except Exception as e:
                        print(f"[ADDuser WARNING]: Account ({session_string[:5]}...) could not join destination chat {inGRob_id}: {e}")
                        bot.send_message(
                            chat_id,
                            f"⚠️ **أحد الحسابات (<code>{phone_number}</code>) لم يتمكن من الانضمام إلى المجموعة الوجهة.**\nالخطأ: <code>{e}</code>",
                            parse_mode="HTML"
                        )
                        continue

                    while remaining_users and added_this_session < numberMin and (target_add_count is None or total_added_count < target_add_count):
                        user_to_add = remaining_users[0]

                        try:
                            await app_client.add_chat_members(inGRob_id, user_to_add)
                            print(f"✅ تم إضافة {user_to_add} بواسطة {phone_number}")
                            added_this_session += 1
                            total_added_count += 1
                            DB.update_added_members_count(account_id) # Update the count for this specific account
                            remaining_users.pop(0)
                            successful_users.append(user_to_add)

                            if total_added_count % 10 == 0:
                                bot.send_message(
                                    chat_id,
                                    f"📊 **تم إضافة {total_added_count} عضو حتى الآن.**",
                                    parse_mode="HTML"
                                )
                            await asyncio.sleep(2)

                        except errors.FloodWait as e:
                            print(f"Flood wait detected for session {session_string[:10]}. Moving to next account. Wait: {e.value}s")
                            bot.send_message(
                                chat_id,
                                f"⚠️ **توقف مؤقت للحساب** (<code>{phone_number}</code>) **بسبب قيود التيليجرام (Flood Wait).** سيتم استخدام حساب آخر إذا توفر. المدة: `{e.value} ثانية`",
                                parse_mode="HTML"
                            )
                            break
                        except errors.PeerFlood:
                            print(f"Peer flood detected for session {session_string[:10]}. Moving to next account.")
                            bot.send_message(
                                chat_id,
                                f"⚠️ **توقف مؤقت للحساب** (<code>{phone_number}</code>) **بسبب قيود التيليجرام (Peer Flood).** سيتم استخدام حساب آخر إذا توفر.",
                                parse_mode="HTML"
                            )
                            break
                        except errors.UserPrivacyRestricted:
                            print(f"User {user_to_add} cannot be added due to privacy settings.")
                            bot.send_message(
                                chat_id,
                                f"❌ **فشل إضافة المستخدم** `{user_to_add}`: المستخدم لديه إعدادات خصوصية تمنع إضافته.",
                                parse_mode="HTML"
                            )
                            remaining_users.pop(0)
                            failed_users.append({"username": user_to_add, "reason": str(e)})
                            total_failed_count += 1
                        except errors.UserBlocked:
                            print(f"User {user_to_add} has blocked the bot account.")
                            bot.send_message(
                                chat_id,
                                f"❌ **فشل إضافة المستخدم** `{user_to_add}`: لقد قام المستخدم بحظر الحساب الذي يحاول إضافته.",
                                parse_mode="HTML"
                            )
                            remaining_users.pop(0)
                            total_failed_count += 1
                        except errors.ChatAdminRequired:
                            print(f"Account needs to be an admin in {inGRob_id} to add members.")
                            bot.send_message(
                                chat_id,
                                f"❌ **فشل الإضافة:** الحساب (<code>{phone_number}</code>) يحتاج أن يكون مشرفًا في المجموعة الوجهة لإضافة أعضاء.",
                                parse_mode="HTML"
                            )
                            break
                        except errors.ChatWriteForbidden:
                            print(f"Cannot write in {inGRob_id}. Account might be restricted or group is read-only.")
                            bot.send_message(
                                chat_id,
                                f"❌ **فشل الإضافة:** لا يمكن الكتابة في المجموعة الوجهة (<code>{inGRob_id}</code>). قد يكون الحساب مقيدًا أو المجموعة للقراءة فقط.",
                                parse_mode="HTML"
                            )
                            break
                        except errors.UserNotMutualContact:
                             print(f"User {user_to_add} is not a mutual contact.")
                             bot.send_message(
                                 chat_id,
                                 f"⚠️ **فشل إضافة المستخدم** `{user_to_add}`: ليس جهة اتصال متبادلة (قد يحل الانضمام المباشر عبر اليوزر مشكلة).",
                                 parse_mode="HTML"
                             )
                             remaining_users.pop(0)
                             total_failed_count += 1
                        except Exception as e:
                            print(f"[ADDuser UNEXPECTED ERROR]: Could not add {user_to_add} to {inGRob_id}: {e}")
                            bot.send_message(
                                chat_id,
                                f"❌ **حدث خطأ غير متوقع أثناء إضافة المستخدم** `{user_to_add}`: <code>{e}</code>",
                                parse_mode="HTML"
                            )
                            remaining_users.pop(0)
                            total_failed_count += 1
                        await asyncio.sleep(1)

            except Exception as e:
                print(f"[ADDuser CRITICAL ERROR for session {session_string[:10]}]: {e}")
                bot.send_message(
                    chat_id,
                    f"❌ **حدث خطأ فادح في الحساب** <code>{phone_number}</code>: <code>{e}</code>. سيتم محاولة استخدام حساب آخر.",
                    parse_mode="HTML"
                )
                continue
        
        # Final summary message
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        report_filename = f"report_{timestamp}.txt"

        with open(report_filename, "w", encoding="utf-8") as report_file:
            report_file.write(f"📊 تقرير نقل الأعضاء - {timestamp}\n\n")
            report_file.write(f"✅ تم إضافة {len(successful_users)} عضو:\n")
            for u in successful_users:
                report_file.write(f"- {u}\n")
            report_file.write(f"\n❌ لم يتم إضافة {len(failed_users)} عضو:\n")
            for f in failed_users:
                report_file.write(f"- {f['username']} - {f['reason']}\n")
            report_file.write(f"\n🔚 المتبقي: {len(remaining_users)} عضو\n")

        final_message = f"""
✨ **اكتملت عملية نقل الأعضاء!** ✨

**إحصائيات العملية:**
- **عدد الأعضاء في المصدر:** `{original_users_count}`
- **تمت إضافتهم بنجاح:** `{total_added_count}`
- **فشل إضافتهم:** `{total_failed_count}`
- **المتبقيون (لم تتم محاولة إضافتهم أو فشلوا):** `{len(remaining_users)}`
"""
        bot.send_message(chat_id, final_message, parse_mode="HTML")


    async def GETuser(self, GrobUser_link, Ingrob_link):
        list_sessions = DB.get_all_session_strings()

        if not list_sessions:
            print("[GETuser ERROR]: لا توجد حسابات متاحة لجلب الأعضاء.")
            return []

        chosen_session_string = random.choice(list_sessions)

        GrobUser_id = GrobUser_link.split("/")[-1]
        Ingrob_id = Ingrob_link.split("/")[-1]

        members_usernames = []

        try:
            async with Client(
                f"::memory::{chosen_session_string[:5]}",
                api_id,
                api_hash,
                no_updates=True,
                in_memory=True,
                lang_code="ar",
                session_string=chosen_session_string
            ) as app_client:
                try:
                    await app_client.join_chat(GrobUser_id)
                except errors.UserAlreadyParticipant:
                    print(f"[GETuser INFO]: Account already in source chat {GrobUser_id}.")
                except Exception as e:
                    print(f"[GETuser WARNING]: Could not join source chat {GrobUser_id} with session ({chosen_session_string[:5]}...): {e}")
                    return []

                async for m in app_client.get_chat_members(GrobUser_id):
                    try:
                        if m.user and m.user.username:
                            members_usernames.append(m.user.username)
                    except Exception as e:
                        print(f"[GETuser ERROR - Member Iteration]: {e}")
                        pass

                try:
                    await app_client.leave_chat(GrobUser_id)
                except Exception as e:
                    print(f"[GETuser WARNING]: Could not leave source chat {GrobUser_id}: {e}")

        except Exception as e:
            print(f"[GETuser CRITICAL ERROR]: {e}")
            return []

        print(f"تم جلب {len(members_usernames)} عضو من {GrobUser_id}")
        return members_usernames