DROP TABLE IF EXISTS cancel;
DROP TABLE IF EXISTS entry;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS exam;

CREATE TABLE exam (
    excode CHAR(4) PRIMARY KEY,
    extitle VARCHAR(200) UNIQUE NOT NULL,
    exlocation VARCHAR(200) NOT NULL,
    exdate DATE NOT NULL CHECK (EXTRACT(MONTH FROM exdate) = 11 AND EXTRACT(YEAR FROM exdate) = 2025),
    extime TIME NOT NULL CHECK (extime >= '09:00' AND extime <= '18:00')
);

CREATE TABLE student (
    sno INTEGER PRIMARY KEY,
    sname VARCHAR(200) NOT NULL,
    semail VARCHAR(200) UNIQUE NOT NULL
);

CREATE TABLE entry (
    eno INTEGER PRIMARY KEY,
    excode CHAR(4) NOT NULL,
    sno INTEGER NOT NULL,
    egrade DECIMAL(5,2) CHECK (egrade BETWEEN 0 AND 100),
    CONSTRAINT fk_exam FOREIGN KEY (excode) REFERENCES exam(excode) ON DELETE CASCADE,
    CONSTRAINT fk_student FOREIGN KEY (sno) REFERENCES student(sno) ON DELETE CASCADE
);

CREATE TABLE cancel (
    eno INTEGER,
    excode CHAR(4),
    sno INTEGER,
    cdate TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    cuser VARCHAR(200)
);


COMMENT ON TABLE exam IS 'Holds exam details for CMPS';
COMMENT ON TABLE student IS 'Holds student member details';
COMMENT ON TABLE entry IS 'Records exam entries made by students';
COMMENT ON TABLE cancel IS 'Archives cancelled exam entries when students withdraw';
