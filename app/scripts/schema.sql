-- MySQL schema for Centre de copie
-- Create database first if needed: CREATE DATABASE centre_copie CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS impressions;
DROP TABLE IF EXISTS documents;
DROP TABLE IF EXISTS peripheriques;
DROP TABLE IF EXISTS types_document;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  nom VARCHAR(100) NOT NULL,
  prenom VARCHAR(100) NOT NULL,
  email VARCHAR(190) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  role ENUM('admin','teacher') NOT NULL DEFAULT 'teacher',
  date_creation DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  statut ENUM('active','inactive') NOT NULL DEFAULT 'active'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE types_document (
  id INT PRIMARY KEY AUTO_INCREMENT,
  nom VARCHAR(100) NOT NULL UNIQUE,
  description VARCHAR(255) NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE documents (
  id INT PRIMARY KEY AUTO_INCREMENT,
  nom VARCHAR(255) NOT NULL,
  type_id INT NOT NULL,
  chemin_fichier VARCHAR(255) NOT NULL,
  date_soumission DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_documents_type FOREIGN KEY (type_id) REFERENCES types_document(id)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE peripheriques (
  id INT PRIMARY KEY AUTO_INCREMENT,
  nom VARCHAR(100) NOT NULL,
  type VARCHAR(100) NOT NULL,
  description VARCHAR(255) NULL,
  statut ENUM('available','unavailable') NOT NULL DEFAULT 'available'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE impressions (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  document_id INT NOT NULL,
  nb_copies INT NOT NULL DEFAULT 1,
  options JSON NULL,
  statut ENUM('pending','processing','done','cancelled') NOT NULL DEFAULT 'pending',
  date_demande DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  date_fin DATETIME NULL,
  CONSTRAINT fk_impressions_user FOREIGN KEY (user_id) REFERENCES users(id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_impressions_document FOREIGN KEY (document_id) REFERENCES documents(id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

SET FOREIGN_KEY_CHECKS = 1;

-- Seed data
INSERT INTO users (nom, prenom, email, password, role, statut)
VALUES
  ('Admin', 'Super', 'admin@example.com', '$2b$12$2Gg8yEwO7N6S0x7bq9uWnecJ0M0QbF4xwSx6VtkmJk6F6h0pHk7N2', 'admin', 'active'),
  ('Doe', 'John', 'john.doe@example.com', '$2b$12$2Gg8yEwO7N6S0x7bq9uWnecJ0M0QbF4xwSx6VtkmJk6F6h0pHk7N2', 'teacher', 'active');
-- password hash above is for: Password123!

INSERT INTO types_document (nom, description) VALUES
 ('controle','Documents de contrôle'),
 ('td','Travaux dirigés'),
 ('fiche','Fiches'),
 ('cours','Cours'),
 ('autre','Autres documents');

INSERT INTO peripheriques (nom, type, description, statut) VALUES
 ('HP LaserJet 400', 'imprimante laser', 'A4, Noir/Blanc', 'available'),
 ('Xerox WorkCentre', 'photocopieur', 'A3/A4, Couleur', 'available');
