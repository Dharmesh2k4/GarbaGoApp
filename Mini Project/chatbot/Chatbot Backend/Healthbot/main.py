# from chatterbot import ChatBot
# from flask import Flask, request, jsonify
# from flask_cors import CORS, cross_origin
# from chatterbot.trainers import ChatterBotCorpusTrainer

# app = Flask(__name__)
# CORS(app, resources={r"/api/*": {"origins": "http://your-allowed-origin.com"}})
# app.config['CORS HEADERS'] = 'Content-Type'
# bot = ChatBot('chatterbot', storage_adapter="chatterbot.storage.SQLStorageAdapter")
# bot.storage.drop()
# healthcare_trainer = ChatterBotCorpusTrainer(bot)

# # healthcare_trainer.train('C:/Users/vaghe/PycharmProjects/Healthbot/healthcare_corpus.yml')
# healthcare_trainer.train('C:/Users/vaghe/OneDrive/Desktop/Projects/Mini Project/chatbot/Chatbot Backend/Healthbot/healthcare_corpus.yml')



# @app.route('/')
# @cross_origin()
# def home():
#     return 'Welcome Home'

# @app.route('/user', methods=['POST'])
# @cross_origin()
# def user():
#     try:
#         json_data = request.json
#         user_message = json_data['msg']
#         response = str(bot.get_response(user_message))
#         return response
#     except KeyError:
#         return jsonify({"error": "Invalid request format"}), 400
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

# if __name__ == '__main__':
#     app.run()


from flask import Flask, request, jsonify
from flask_cors import CORS, cross_origin
import mysql.connector
from mysql.connector import Error
from chatterbot import ChatBot
from chatterbot.trainers import ChatterBotCorpusTrainer

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})
app.config['CORS_HEADERS'] = 'Content-Type'

# ✅ MySQL connection setup
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="chatbot"
        )
        return connection
    except Error as e:
        print("Error while connecting to MySQL", e)
        return None


# ✅ Signup Route
@app.route('/signup', methods=['POST'])
@cross_origin()
def signup():
    data = request.json
    fname = data.get('fname')
    lname = data.get('lname')
    email = data.get('email')
    password = data.get('password')

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO users (firstname, lastname, email, password) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (fname, lname, email, password))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify("Success")
    except Error as e:
        print("Error:", e)
        return jsonify("error")


# ✅ Login Route
@app.route('/login', methods=['POST'])
@cross_origin()
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT * FROM users WHERE email = %s AND password = %s"
        cursor.execute(sql, (email, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            return jsonify("Success")
        else:
            return jsonify("Failed")
    except Error as e:
        print("Error:", e)
        return jsonify("error")


# ✅ Forgot Password Route
@app.route('/forgot-password', methods=['POST'])
@cross_origin()
def forgot_password():
    data = request.json
    email = data.get('email')
    new_password = data.get('password')

    if not email or not new_password:
        return jsonify("Email and password are required")

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Check if email exists
        check_query = "SELECT * FROM users WHERE email = %s"
        cursor.execute(check_query, (email,))
        user = cursor.fetchone()

        if not user:
            cursor.close()
            conn.close()
            return jsonify("Email not found")

        # Update password
        update_query = "UPDATE users SET password = %s WHERE email = %s"
        cursor.execute(update_query, (new_password, email))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify("Success")
    except Error as e:
        print("Error:", e)
        return jsonify("error")


# ✅ ChatterBot Setup
bot = ChatBot('chatterbot', storage_adapter="chatterbot.storage.SQLStorageAdapter")
bot.storage.drop()
healthcare_trainer = ChatterBotCorpusTrainer(bot)

# Train chatbot
healthcare_trainer.train('C:/Users/vaghe/OneDrive/Desktop/Projects/Mini Project/chatbot/Chatbot Backend/Healthbot/healthcare_corpus.yml')


@app.route('/')
@cross_origin()
def home():
    return 'Welcome Home'


@app.route('/user', methods=['POST'])
@cross_origin()
def user():
    try:
        json_data = request.json
        user_message = json_data['msg']
        response = str(bot.get_response(user_message))
        return jsonify({"response": response})
    except KeyError:
        return jsonify({"error": "Invalid request format"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(port=5000, debug=True)
