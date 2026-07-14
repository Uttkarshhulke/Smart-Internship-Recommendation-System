DROP DATABASE IF EXISTS internship_db;

CREATE DATABASE internship_db;

USE internship_db;

CREATE TABLE users(
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    cgpa DECIMAL(3,2) CHECK(cgpa BETWEEN 0 AND 10),
    branch VARCHAR(50) NOT NULL,
    phone VARCHAR(15)
);

CREATE TABLE skills(
    skill_id INT AUTO_INCREMENT PRIMARY KEY,
    skill_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE user_skills(
    user_id INT,
    skill_id INT,

    PRIMARY KEY(user_id, skill_id),

    FOREIGN KEY(user_id)
    REFERENCES users(user_id)
    ON DELETE CASCADE,

    FOREIGN KEY(skill_id)
    REFERENCES skills(skill_id)
    ON DELETE CASCADE
);

CREATE TABLE companies(
    company_id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(100) UNIQUE NOT NULL,
    location VARCHAR(100)
);

CREATE TABLE internships(
    internship_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    company_id INT,
    stipend INT,
    duration_months INT,

    FOREIGN KEY(company_id)
    REFERENCES companies(company_id)
    ON DELETE CASCADE
);

CREATE TABLE internship_skills(
    internship_id INT,
    skill_id INT,

    PRIMARY KEY(internship_id, skill_id),

    FOREIGN KEY(internship_id)
    REFERENCES internships(internship_id)
    ON DELETE CASCADE,

    FOREIGN KEY(skill_id)
    REFERENCES skills(skill_id)
    ON DELETE CASCADE
);

CREATE TABLE applications(
    application_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    internship_id INT,
    applied_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'Pending',

    UNIQUE(user_id, internship_id),

    FOREIGN KEY(user_id)
    REFERENCES users(user_id)
    ON DELETE CASCADE,

    FOREIGN KEY(internship_id)
    REFERENCES internships(internship_id)
    ON DELETE CASCADE
);

CREATE TABLE logs(
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    message VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO skills(skill_name)
VALUES
('Python'),
('Java'),
('C++'),
('SQL'),
('Machine Learning'),
('Deep Learning'),
('HTML'),
('CSS'),
('JavaScript'),
('React'),
('NodeJS'),
('MongoDB'),
('Data Analysis'),
('Power BI'),
('Excel'),
('Cloud Computing'),
('Cyber Security'),
('UI UX'),
('Android Development'),
('Communication');

INSERT INTO companies(company_name,location)
VALUES
('TCS','Pune'),
('Infosys','Bangalore'),
('Wipro','Hyderabad'),
('Google','Hyderabad'),
('Microsoft','Bangalore'),
('Amazon','Pune'),
('Capgemini','Mumbai'),
('Deloitte','Pune'),
('IBM','Bangalore'),
('Accenture','Chennai'),
('Tech Mahindra','Pune'),
('Cognizant','Hyderabad'),
('Oracle','Bangalore'),
('HCL','Noida'),
('Zoho','Chennai'),
('Paytm','Noida'),
('Flipkart','Bangalore'),
('Adobe','Hyderabad'),
('Reliance Jio','Mumbai'),
('Persistent','Pune');

INSERT INTO internships(title,company_id,stipend,duration_months)
VALUES
('Python Developer Intern',1,15000,6),
('Java Developer Intern',2,12000,6),
('Frontend Developer Intern',3,10000,4),
('Data Analyst Intern',4,25000,6),
('Machine Learning Intern',5,30000,6),
('Cloud Engineer Intern',6,22000,6),
('Cyber Security Intern',7,18000,6),
('UI UX Designer Intern',8,12000,4),
('React Developer Intern',9,16000,6),
('NodeJS Developer Intern',10,17000,6),
('MongoDB Intern',11,14000,4),
('Android Developer Intern',12,18000,6),
('SQL Developer Intern',13,15000,6),
('Deep Learning Intern',14,25000,6),
('Power BI Intern',15,13000,4),
('Excel Data Intern',16,10000,3),
('Communication Executive Intern',17,9000,3),
('Full Stack Developer Intern',18,28000,6),
('AI Engineer Intern',19,32000,6),
('Software Engineer Intern',20,20000,6);

INSERT INTO internship_skills
VALUES
(1,1),
(1,4),

(2,2),
(2,4),

(3,7),
(3,8),
(3,9),

(4,13),
(4,15),

(5,1),
(5,5),

(6,16),

(7,17),

(8,18),

(9,9),
(9,10),

(10,10),
(10,11),

(11,12),

(12,19),
(12,2),

(13,4),

(14,5),
(14,6),

(15,14),

(16,15),

(17,20),

(18,7),
(18,8),
(18,9),
(18,10),
(18,11),

(19,1),
(19,5),
(19,6),

(20,2),
(20,3),
(20,4);

INSERT INTO users(name,email,cgpa,branch,phone)
VALUES
('Amit','amit@gmail.com',8.5,'AI','9876543210'),
('Priya','priya@gmail.com',9.1,'CS','9876543211'),
('Rahul','rahul@gmail.com',7.8,'DS','9876543212'),
('Sneha','sneha@gmail.com',8.9,'IT','9876543213'),
('Karan','karan@gmail.com',7.5,'AI','9876543214'),
('Neha','neha@gmail.com',9.2,'CS','9876543215'),
('Arjun','arjun@gmail.com',8.1,'DS','9876543216'),
('Pooja','pooja@gmail.com',8.7,'IT','9876543217'),
('Rohit','rohit@gmail.com',7.9,'AI','9876543218'),
('Simran','simran@gmail.com',9.0,'CS','9876543219');

INSERT INTO user_skills
VALUES
(1,1),
(1,4),
(1,5),

(2,2),
(2,4),
(2,9),

(3,13),
(3,15),

(4,7),
(4,8),
(4,9),

(5,17),

(6,5),
(6,6),

(7,10),
(7,11),

(8,18),

(9,16),

(10,20);

CREATE VIEW internship_view AS
SELECT
i.internship_id,
i.title,
c.company_name,
i.stipend
FROM internships i
JOIN companies c
ON i.company_id = c.company_id;

CREATE INDEX idx_user_email
ON users(email);

CREATE INDEX idx_company_name
ON companies(company_name);

DELIMITER //

CREATE PROCEDURE get_user_applications(IN uid INT)

BEGIN

SELECT
u.name,
i.title,
a.status
FROM applications a
JOIN users u
ON a.user_id = u.user_id
JOIN internships i
ON a.internship_id = i.internship_id
WHERE u.user_id = uid;

END //

DELIMITER ;

DELIMITER //

CREATE FUNCTION total_applications(uid INT)

RETURNS INT

DETERMINISTIC

BEGIN

DECLARE total INT;

SELECT COUNT(*)
INTO total
FROM applications
WHERE user_id = uid;

RETURN total;

END //

DELIMITER ;

DELIMITER //

CREATE TRIGGER application_trigger

AFTER INSERT
ON applications

FOR EACH ROW

BEGIN

INSERT INTO logs(message)

VALUES(
CONCAT(
'User ',
NEW.user_id,
' applied for internship ',
NEW.internship_id
)
);

END //

DELIMITER ;

START TRANSACTION;

INSERT INTO applications(user_id,internship_id)
VALUES(1,1);

SAVEPOINT before_second_insert;

INSERT INTO applications(user_id,internship_id)
VALUES(2,5);

ROLLBACK TO before_second_insert;

COMMIT;

SELECT
u.name,
i.title,
c.company_name
FROM applications a
JOIN users u
ON a.user_id = u.user_id
JOIN internships i
ON a.internship_id = i.internship_id
JOIN companies c
ON i.company_id = c.company_id;

SELECT
branch,
COUNT(*) AS total_students
FROM users
GROUP BY branch;

SELECT name
FROM users
WHERE cgpa >
(
    SELECT AVG(cgpa)
    FROM users
);

SELECT * FROM internship_view;

CALL get_user_applications(1);

SELECT total_applications(1);
INSERT INTO skills(skill_name)
VALUES
('Python'),
('Java'),
('C'),
('C++'),
('SQL'),
('Machine Learning'),
('Deep Learning'),
('Data Science'),
('Artificial Intelligence'),
('HTML'),
('CSS'),
('JavaScript'),
('React'),
('Angular'),
('NodeJS'),
('ExpressJS'),
('MongoDB'),
('MySQL'),
('PostgreSQL'),
('Firebase'),
('Power BI'),
('Tableau'),
('Excel'),
('Data Analysis'),
('Cloud Computing'),
('AWS'),
('Azure'),
('Google Cloud'),
('Cyber Security'),
('Ethical Hacking'),
('Networking'),
('Linux'),
('Git'),
('GitHub'),
('Docker'),
('Kubernetes'),
('UI UX'),
('Figma'),
('Canva'),
('Android Development'),
('Flutter'),
('Kotlin'),
('Communication'),
('Leadership'),
('Problem Solving'),
('Team Work'),
('Time Management'),
('Computer Vision'),
('NLP'),
('Big Data');
INSERT INTO internships(title,company_id,stipend,duration_months)
VALUES
('Backend Developer Intern',1,18000,6),
('Frontend Engineer Intern',2,16000,6),
('Full Stack Developer Intern',3,25000,6),
('Python Automation Intern',4,17000,4),
('Java SpringBoot Intern',5,22000,6),
('Cloud Support Intern',6,20000,6),
('AWS Intern',7,24000,6),
('Azure Intern',8,24000,6),
('Cyber Security Analyst Intern',9,23000,6),
('Ethical Hacking Intern',10,21000,6),
('Data Visualization Intern',11,18000,4),
('Business Analyst Intern',12,17000,4),
('AI Research Intern',13,35000,6),
('Computer Vision Intern',14,32000,6),
('NLP Intern',15,30000,6),
('Big Data Engineer Intern',16,28000,6),
('DevOps Intern',17,26000,6),
('Docker Intern',18,22000,4),
('Kubernetes Intern',19,25000,6),
('GitHub Management Intern',20,12000,3),
('Linux Administrator Intern',1,18000,6),
('Networking Intern',2,15000,4),
('Database Administrator Intern',3,21000,6),
('Firebase Developer Intern',4,16000,4),
('Flutter Developer Intern',5,20000,6),
('Kotlin Android Intern',6,22000,6),
('UI UX Research Intern',7,15000,4),
('Figma Designer Intern',8,14000,3),
('Tableau Intern',9,18000,4),
('Power BI Analyst Intern',10,19000,4),
('PostgreSQL Intern',11,17000,4),
('MongoDB Database Intern',12,18000,4),
('React Native Intern',13,23000,6),
('Angular Developer Intern',14,22000,6),
('ExpressJS Backend Intern',15,20000,6),
('Software Testing Intern',16,15000,4),
('QA Automation Intern',17,17000,4),
('Prompt Engineering Intern',18,30000,6),
('Generative AI Intern',19,35000,6),
('Data Engineer Intern',20,28000,6);

INSERT INTO internship_skills
VALUES
(21,15),
(21,16),

(22,10),
(22,11),
(22,12),

(23,10),
(23,11),
(23,12),
(23,15),
(23,16),

(24,1),

(25,2),

(26,25),

(27,26),

(28,27),

(29,29),

(30,30),

(31,21),
(31,22),

(32,24),
(32,23),

(33,9),
(33,6),

(34,48),

(35,49),

(36,50),

(37,35),

(38,35),

(39,36),

(40,34),

(41,32),

(42,31),

(43,18),

(44,20),

(45,41),

(46,42),

(47,37),

(48,38),

(49,22),

(50,21),

(51,19),

(52,17),

(53,13),

(54,14),

(55,16),

(56,45),

(57,45),

(58,9),

(59,9),
(59,6),

(60,8),
(60,24);