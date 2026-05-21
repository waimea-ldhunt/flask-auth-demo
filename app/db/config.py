#============================================================================
# Database schema and seed data configuration
#============================================================================


#----------------------------------------------------------------------------
# Table definitions
#----------------------------------------------------------------------------
# Define your tables with a name, a schema and optional seed/sample data,
# using this format, and then add the tables to the Table Registry below:
#
# class TableName:
#     NAME      = "name"
#     SCHEMA    = "CREATE TABLE name (...)"
#     SEED_DATA = "INSERT INTO name (...)" or None
#----------------------------------------------------------------------------

class UserTable:

    NAME = "users"

    SCHEMA = """
        CREATE TABLE IF NOT EXISTS users (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            forename        TEXT NOT NULL,
            surname         TEXT NOT NULL,
            username        TEXT NOT NULL,
            password_hash   TEXT NOT NULL,
            is_admin        INTEGER DEFAULT 0
        )
    """

    SEED_DATA = """
        INSERT INTO users (id, forename, surname, username, password_hash, is_admin)
        VALUES (1, "Bingus", "Jones", "bingo", "scrypt:32768:8:1$n7eJTucLbaGmUpAM$c1776374a8d456a6eaf61bccc08db5e1fcc4ff3b3983d364c45ab13074255eeae0a393afb11f99a9fe63fb1d980992ace17a72ba70324523b11e92e36cbe4252", 1),
               (2, "John", "John", "johnmaster68", "scrypt:32768:8:1$n7eJTucLbaGmUpAM$c1776374a8d456a6eaf61bccc08db5e1fcc4ff3b3983d364c45ab13074255eeae0a393afb11f99a9fe63fb1d980992ace17a72ba70324523b11e92e36cbe4252", 0)
    """

class MessageTable:
    NAME = "messages"

    SCHEMA = """
        CREATE TABLE IF NOT EXISTS messages (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            title           TEXT NOT NULL,
            body            TEXT NOT NULL,

            FOREIGN KEY(user_id) REFERENCES user(id)
        )
    """

    SEED_DATA = """ 
        INSERT INTO messages (user_id, title, body)
        VALUES (1,"Hello World!","My name is Bingus"),
               (2,"John Creates the Universe","Universe initialized. Please stand by for further commands")
    """



#----------------------------------------------------------------------------
# Table registry
#----------------------------------------------------------------------------
# Register all of your tables by adding them to the TABLES list here:
#
# TABLES = [
#     UserTable,
#     
#    
# ]
#
# Note: The table order is important - Create the tables that have
#       foreign keys AFTER the tables they link to have been created
#----------------------------------------------------------------------------

TABLES = [
    UserTable,
    MessageTable
    # Add more tables here...
]

