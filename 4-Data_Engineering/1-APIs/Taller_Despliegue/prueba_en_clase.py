from flask import Flask

app = Flask(__name__)
app.config["DEBUG"] = True

# End Point "/"
@app.route('/', methods=['GET'])
def home():
    return "<h1>Nuestra API</h1><p>Esta es una API para practicar en clase.</p>"

app.run()