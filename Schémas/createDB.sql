-- Création de l'entrepot de données
DROP DATABASE IF EXISTS MOODALLY;
CREATE DATABASE MOODALLY;
USE MOODALLY;

CREATE TABLE d_lien(
  urlLien VARCHAR(300) PRIMARY KEY,
  platform ENUM('REDDIT','TWITTER') NOT NULL
);

CREATE TABLE f_post(
  url VARCHAR(300),
  dateTime TIMESTAMP NOT NULL,
  utilisateur VARCHAR(100) NOT NULL,
  contenu VARCHAR(3000) NOT NULL,
  sentiment ENUM('POSITIF', 'NEGATIF', 'NEUTRE') NOT NULL,
  PRIMARY KEY(url, sentiment, dateTime),
  CONSTRAINT FKurl FOREIGN KEY (url) REFERENCES d_lien(urlLien)
);
