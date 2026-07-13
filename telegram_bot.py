#!/usr/bin/env python3
"""
Telegram bot script with:
- Random responses from a customizable list
- Admin logging of user interactions
- Admin exemption (admin messages are not replied to or logged)
- Scheduled messages at specific Beijing times
"""

import requests
import time
import random
from datetime import datetime, timezone, timedelta

# Configuration
BOT_TOKEN = "8896227714:AAGPi2p9dxNvDsAoT2wX2TxGUvJBGHkwuZ8"
ADMIN_USER_ID = 8675440011  # User to receive logs and scheduled messages

# List of random responses (Edit this list with your own messages)
RESPONSE_LIST = [
    "ကိုမေကိုလိုး",
    "မင်းမေလင် မဟုတ်ဘူး ",
    "လီးရုပ်",
    "စပစား",
    "မအေပေး",
    "ကိုယ့်ဖွားကိုယ်ချောင်း",
    "နှမပေး",
    "လီးစား",
    "ဘောဘဲဟျောင့် ",
    "စောက်ပေါလာမလုပ်နဲ့ ",
    "စောက်ရူး ပါကွာ ",
    "မင်းကိုစောက်ခွက်ရိုက်တော့မယ်",
    "ဒိုးတော့မင်းဒိုးတော့ "
]

# Scheduled message times in Beijing Time (UTC+8)
SCHEDULED_TIMES = ["11:00", "03:00", "06:30"]
SCHEDULED_MESSAGE = "ထမင်းစားချိန်ရောက်ပြီသားကြီး"

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text
    }
    
    response = requests.post(url, json=payload)
    return response.json()

def get_beijing_time():
    """Get current time in Beijing (UTC+8)"""
    utc_now = datetime.now(timezone.utc)
    beijing_offset = timedelta(hours=8)
    beijing_time = utc_now + beijing_offset
    return beijing_time

def check_scheduled_messages(last_check_time):
    """Check if any scheduled time has passed and send message"""
    current_beijing = get_beijing_time()
    current_time_str = current_beijing.strftime("%H:%M")
    
    # Only check if minute changed to avoid sending multiple times in same minute
    if last_check_time is None or current_beijing.minute != last_check_time.minute:
        for sched_time in SCHEDULED_TIMES:
            if current_time_str == sched_time:
                print(f"Scheduled time {sched_time} reached! Sending message to admin.")
                send_message(ADMIN_USER_ID, SCHEDULED_MESSAGE)
                return current_beijing
    
    return last_check_time

def start_bot():
    # Send initial "hi" to the admin user
    print(f"Sending initial message to {ADMIN_USER_ID}...")
    result = send_message(ADMIN_USER_ID, "hi")
    
    if result.get("ok"):
        print("Initial message sent successfully!")
    else:
        print(f"Failed to send initial message: {result}")
    
    # Start polling for updates
    print("Bot is now listening for messages...")
    offset = 0
    last_check_time = None
    
    while True:
        try:
            # Check scheduled messages
            last_check_time = check_scheduled_messages(last_check_time)
            
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
            params = {
                "offset": offset,
                "timeout": 10
            }
            response = requests.get(url, params=params)
            updates = response.json()
            
            if updates.get("ok"):
                results = updates.get("result", [])
                for update in results:
                    offset = update["update_id"] + 1
                    
                    if "message" in update:
                        message = update["message"]
                        chat_id = message["chat"]["id"]
                        text = message.get("text", "")
                        sender_name = message.get("from", {}).get("first_name", "Unknown")
                        
                        print(f"Received message from {sender_name} ({chat_id}): {text}")
                        
                        # Skip if message is from admin
                        if str(chat_id) == str(ADMIN_USER_ID):
                            print("Message from admin - no reply or log needed.")
                            continue
                        
                        # Choose random response
                        random_response = random.choice(RESPONSE_LIST)
                        
                        # Send response to user
                        send_response = send_message(chat_id, random_response)
                        if send_response.get("ok"):
                            print(f"Replied to {chat_id} with: {random_response}")
                        else:
                            print(f"Failed to reply to {chat_id}: {send_response}")
                        
                        # Log to admin: who sent what and bot's response
                        log_message = f"User: {sender_name} ({chat_id})\nSent: {text}\nBot replied: {random_response}"
                        log_result = send_message(ADMIN_USER_ID, log_message)
                        if log_result.get("ok"):
                            print("Log sent to admin.")
                        else:
                            print(f"Failed to send log to admin: {log_result}")
                            
            else:
                print(f"Error getting updates: {updates}")
                
        except Exception as e:
            print(f"An error occurred: {e}")
            time.sleep(5)

if __name__ == "__main__":
    start_bot()
