-- Création de l'entrepot de données
DROP DATABASE IF EXISTS MOODALLY;
CREATE DATABASE MOODALLY;
USE MOODALLY;

-- Création des tables
CREATE TABLE D_emotion(
  sentimentEmotion ENUM(1,2,3,4,5) PRIMARY KEY,
  tonEmotion ENUM('POSITIF', 'NEGATIF', 'NEUTRE') NOT NULL
);

CREATE TABLE D_lien(
  urlLien VARCHAR(300) PRIMARY KEY,
  platform ENUM('REDDIT','TWITTER') NOT NULL
);

CREATE TABLE F_post(
  url VARCHAR(300),
  sentiment ENUM(1,2,3,4,5),
  dateTime TIMESTAMP NOT NULL,
  utilisateur VARCHAR(100) NOT NULL,
  contenu VARCHAR(300) NOT NULL,
  PRIMARY KEY(url, sentiment dateTime),
  CONSTRAINT FKurl FOREIGN KEY (url) REFERENCES D_lien(urlLien),
  CONSTRAINT FKsentiment FOREIGN KEY (sentiment) REFERENCES D_emotion(sentimentEmotion)
);
