from flask import Flask, redirect, request
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = 'Bisti2024'

CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')
REDIRECT_URI = os.getenv('REDIRECT_URI')
BOT_TOKEN = os.getenv('BOT_TOKEN')
GUILD_ID = os.getenv('GUILD_ID')
ROLE_ID = os.getenv('ROLE_ID')

@app.route('/')
def home():
    return "Hello! In order to verify, press the verify button in the designated discord channel. (CREATED BY @theshadow03001)"

@app.route('/authorize')
def authorize():
    oauth_url = f"https://discord.com/oauth2/authorize?client_id={CLIENT_ID}&response_type=code&redirect_uri={REDIRECT_URI}&scope=identify+guilds.join"
    return redirect(oauth_url)

@app.route('/callback')
def callback():
    code = request.args.get('code')
    if not code:
        return "Error: No code provided."

    data = {
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': REDIRECT_URI
    }
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}

    token_response = requests.post("https://discord.com/api/oauth2/token", data=data, headers=headers)
    token_json = token_response.json()
    access_token = token_json.get("access_token")

    if not access_token:
        return f"Error getting token: {token_json}"

    user_headers = {"Authorization": f"Bearer {access_token}"}
    user_response = requests.get("https://discord.com/api/users/@me", headers=user_headers)
    user_data = user_response.json()
    user_id = user_data.get("id")
    username = user_data.get("username")

    add_to_guild_url = f"https://discord.com/api/guilds/{GUILD_ID}/members/{user_id}"
    bot_headers = {
        "Authorization": f"Bot {BOT_TOKEN}",
        "Content-Type": "application/json"
    }
    json_body = {"access_token": access_token}

    requests.put(add_to_guild_url, headers=bot_headers, json=json_body)

    add_role_url = f"https://discord.com/api/guilds/{GUILD_ID}/members/{user_id}/roles/{ROLE_ID}"
    requests.put(add_role_url, headers=bot_headers)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Authorization Complete</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                background: linear-gradient(135deg, #7289da 0%, #4e5d94 100%);
                margin: 0;
                color: white;
            }}
            .container {{
                text-align: center;
                background: rgba(0, 0, 0, 0.2);
                padding: 40px;
                border-radius: 15px;
                box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
                backdrop-filter: blur( 4px );
                border: 1px solid rgba(255, 255, 255, 0.18);
            }}
            h1 {{ color: #43b581; margin-bottom: 10px; font-size: 2.5em; }}
            p {{ font-size: 1.2em; margin-bottom: 30px; }}
            .button {{
                padding: 12px 24px;
                background: #43b581;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                font-weight: bold;
                transition: transform 0.2s;
                display: inline-block;
            }}
            .button:hover {{ transform: scale(1.05); background: #3ca374; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Authorized!</h1>
            <p>Welcome, <strong>{username}</strong>.<br>You have been successfully authorized.</p>
            <a href="discord:///" class="button">Return to Discord</a>
        </div>
    </body>
    </html>
    """

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
