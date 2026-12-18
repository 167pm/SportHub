CREATE TABLE clubs (
	id SERIAL NOT NULL,
	name VARCHAR(100) NOT NULL,
	slug VARCHAR(60) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (name),
	UNIQUE (slug)
);
CREATE TABLE criteria (
	id SERIAL NOT NULL,
	name VARCHAR(100) NOT NULL,
	weight FLOAT NOT NULL,
	PRIMARY KEY (id),
	CHECK (weight > 0),
	UNIQUE (name)
);
CREATE TABLE employees (
	id SERIAL NOT NULL,
	club_id INTEGER NOT NULL,
	name VARCHAR(120) NOT NULL,
	position VARCHAR(100) NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(club_id) REFERENCES clubs (id)
);
CREATE INDEX ix_employees_club_id ON employees (club_id);
CREATE TABLE feedback (
	id SERIAL NOT NULL,
	club_id INTEGER NOT NULL,
	rating INTEGER NOT NULL,
	recommendation INTEGER NOT NULL,
	comment TEXT NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CHECK (rating between 1 and 5),
	CHECK (recommendation between 0 and 10),
	FOREIGN KEY(club_id) REFERENCES clubs (id)
);
CREATE INDEX ix_feedback_club_id ON feedback (club_id);
CREATE INDEX ix_feedback_created_at ON feedback (created_at);
CREATE TABLE users (
	id SERIAL NOT NULL,
	username VARCHAR(100) NOT NULL,
	password_hash VARCHAR(200) NOT NULL,
	role VARCHAR(20) NOT NULL,
	club_id INTEGER,
	PRIMARY KEY (id),
	CHECK (role in ('admin','manager','viewer')),
	UNIQUE (username),
	FOREIGN KEY(club_id) REFERENCES clubs (id)
);
CREATE TABLE assessments (
	id SERIAL NOT NULL,
	employee_id INTEGER NOT NULL,
	author_id INTEGER NOT NULL,
	score FLOAT NOT NULL,
	created_at TIMESTAMP WITH TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CHECK (score >= 0 and score <= 100),
	FOREIGN KEY(employee_id) REFERENCES employees (id),
	FOREIGN KEY(author_id) REFERENCES users (id)
);
CREATE INDEX ix_assessments_created_at ON assessments (created_at);
CREATE INDEX ix_assessments_employee_id ON assessments (employee_id);
CREATE TABLE answers (
	id SERIAL NOT NULL,
	assessment_id INTEGER NOT NULL,
	criterion_id INTEGER NOT NULL,
	value INTEGER NOT NULL,
	weight FLOAT NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (assessment_id, criterion_id),
	CHECK (value between 1 and 5),
	CHECK (weight > 0),
	FOREIGN KEY(assessment_id) REFERENCES assessments (id),
	FOREIGN KEY(criterion_id) REFERENCES criteria (id)
);
CREATE INDEX ix_answers_assessment_id ON answers (assessment_id);
