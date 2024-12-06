import pickle
import datetime
import numpy as np
from tensorflow.keras.preprocessing.sequence import pad_sequences
import mysql.connector
import pandas as pd
from dotenv import load_dotenv
import os

# Fonction pour charger le modèle et le tokenizer sauvegardés
def load_model_and_tokenizer():
    with open('./classifier_modelV1.pickle', 'rb') as model_file:
        model = pickle.load(model_file)
    
    with open('./tokenizerV1.pickle', 'rb') as tokenizer_file:
        tokenizer = pickle.load(tokenizer_file)
    
    return model, tokenizer

# Fonction pour prédire l'émotion à partir du texte
def predict_emotion(text, model, tokenizer):
    # Préparer le texte pour la prédiction
    sequence = tokenizer.texts_to_sequences([text])
    padded_sequence = pad_sequences(sequence, maxlen=1, padding='post')  # Adaptez maxlen si nécessaire
    
    # Prédire l'émotion avec le modèle
    prediction = model.predict(padded_sequence)[0]
    predicted_class = np.argmax(prediction)
    
    # Définir les labels des émotions
    #emotion_labels = ['Sadness', 'Joy', 'Love', 'Anger', 'Fear', 'Surprise']
    emotion_final_labels = [('POSITIF', [1, 2]), ('NEUTRE', [5]), ('NEGATIF', [0, 3, 4])]
    
    # Trouver l'étiquette finale en fonction de la classe prédite
    for label, classes in emotion_final_labels:
        if predicted_class in classes:
            return label
    
   # return emotion_labels[predicted_class]

# Fonction pour insérer les données du CSV + les emotions liées dans la table f_post
def insert_emotions_to_db(csv_file_path):
    # Lire le fichier CSV
    df = pd.read_csv(csv_file_path)
    #Chargement du modèle et du tokenizer
    model, tokenizer = load_model_and_tokenizer()
    # Charger les variables d'environnement à partir du fichier .env
    load_dotenv()

    # Récupérer les informations de connexion à la base de données
    host = os.getenv('DB_HOST')
    user = os.getenv('DB_USER')
    password = os.getenv('DB_PASSWORD')
    database = os.getenv('DB_NAME')

    # Connexion à la base de données
    connection = mysql.connector.connect(
        host=host,
        user=user,
        password=password,
        database=database,
        collation='utf8_general_ci'
        )
    cursor = connection.cursor()

    # Insertion des données
    for index, row in df.iterrows():

        cursor.execute("SELECT COUNT(*) FROM d_lien WHERE urlLien = %s", (row['url'],))
        if cursor.fetchone()[0] == 0:
            # Insert the URL into the d_lien table if it does not exist
            cursor.execute("INSERT INTO d_lien (urlLien) VALUES (%s)", (row['url'],))

        query = """
        INSERT INTO f_post (url, dateTime ,  utilisateur, contenu, sentiment)
        VALUES ( %s, %s, %s, %s, %s)
        """
        date_time = datetime.datetime.fromtimestamp(row['timestamp']).strftime('%Y-%m-%d %H:%M:%S')

        print(row['text'])
        print(row['url'])
        print(row['author'])
        print(predict_emotion(row['text'], model, tokenizer))
        cursor.execute(query, (row['url'], date_time, row['author'], row['text'], predict_emotion(row['text'], model, tokenizer)))

    # Commit des transactions et fermeture de la connexion
    connection.commit()
    cursor.close()
    connection.close()

# Exemple d'utilisation
csv_file_path = '/var/data/csv/cleaned_data.csv'  # Chemin du fichier CSV dans le volume Docker
insert_emotions_to_db(csv_file_path)

# docker build -t "moodally1" .   
# docker run -p 3606:3606 moodally1
# docker run -ti --name moodally1 -v cleanedDataVolume:/var/data/csv moodally1
