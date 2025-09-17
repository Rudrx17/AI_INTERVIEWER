CREATE TABLE Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('user', 'recruiter'))
);

CREATE TABLE Candidates (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE AptitudeResults (
    id INTEGER PRIMARY KEY,
    candidate_id INTEGER,
    score INTEGER,
    FOREIGN KEY (candidate_id) REFERENCES Candidates (id)
);

CREATE TABLE CodingResults (
    id INTEGER PRIMARY KEY,
    candidate_id INTEGER,
    score INTEGER,
    log TEXT,
    FOREIGN KEY (candidate_id) REFERENCES Candidates (id)
);

CREATE TABLE InterviewResults (
    id INTEGER PRIMARY KEY,
    candidate_id INTEGER,
    transcript TEXT,
    evaluation TEXT,
    FOREIGN KEY (candidate_id) REFERENCES Candidates (id)
);
