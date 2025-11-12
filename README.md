You’ll need:

Python 3.10+

pip (Python package manager)

Virtualenv (recommended)

(Optional) a free Mailtrap or any SMTP test account for sending emails

🏗️ 2. Extract and set up the project

Unzip the downloaded file:

unzip pier39.zip
cd pier39


Create and activate a virtual environment:

python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate


Install dependencies:

pip install -r requirements.txt

⚙️ 3. Configure environment variables

Copy the sample file:

cp .env.sample .env


Edit .env and fill in your settings, for example:

FLASK_ENV=development
DATABASE_URL=sqlite:///newsletter.db
SMTP_HOST=smtp.mailtrap.io
SMTP_PORT=587
SMTP_USER=<your-mailtrap-username>
SMTP_PASS=<your-mailtrap-password>
MAIL_FROM=your@email.com
SCHEDULER_INTERVAL_SECONDS=60


💡 For quick testing, you can run a local debug SMTP server instead of using Mailtrap:

python -m smtpd -c DebuggingServer -n localhost:1025


Then in .env, set:

SMTP_HOST=localhost
SMTP_PORT=1025

🚀 4. Initialize the database

Run the Flask app once and create tables:

python app.py


In another terminal, initialize DB:

curl -X POST http://localhost:5000/init-db

📡 5. Using the API

Now your app (and scheduler) are running on:

http://localhost:5000


Here are example API calls using curl:

➕ Create a topic
curl -X POST -H "Content-Type: application/json" \
-d '{"name":"daily-news","description":"Daily summary"}' \
http://localhost:5000/topics

➕ Add a subscriber
curl -X POST -H "Content-Type: application/json" \
-d '{"email":"alice@example.com","topic_id":1}' \
http://localhost:5000/subscribers

➕ Schedule content
curl -X POST -H "Content-Type: application/json" \
-d '{"title":"Morning Update","body":"Good morning!","topic_id":1,"scheduled_time":"2025-11-06T12:00:00"}' \
http://localhost:5000/content


The scheduler (running in the background) will automatically send the email when scheduled_time ≤ current UTC time.

🧪 6. Verify

If using a debug SMTP server, you’ll see the emails printed in the terminal running that server.
If using Mailtrap or another real SMTP, check your inbox or Mailtrap inbox.
