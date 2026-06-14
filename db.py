from pymysql import connect, Connection
from pymysql.cursors import DictCursor
from environs import Env

env = Env()
env.read_env()


class Database:
    def __init__(self,
                 db_name: str,
                 db_user: str,
                 db_password: str,
                 db_host: str,
                 db_port: int
        ) -> None:
        self.db_name = db_name
        self.db_user = db_user
        self.db_password = db_password
        self.db_host = db_host
        self.db_port = db_port
    
    def get_connection(self) -> Connection:
        return connect(
            database=self.db_name,
            user=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            cursorclass=DictCursor
        )

    def execute(self, sql: str, args: tuple = (), commit = False, fetchone = False, fetchall = False):
        connection = self.get_connection()
        cursor = connection.cursor()
        cursor.execute(query=sql, args=args)

        if commit:
            connection.commit()

        if fetchall and fetchone:
            raise ValueError("Fetchall va Fetchone bir vaqtda yuborilishi mumkin emas")

        result = None

        if fetchone:
            result = cursor.fetchone()

        elif fetchall:
            result = cursor.fetchall()

        connection.close()
        return result
        

    def create_user_table(self):
        sql = """
            CREATE TABLE IF NOT EXISTS users(
            id INT AUTO_INCREMENT PRIMARY KEY,
            telegram_id BIGINT UNIQUE NOT NULL,
            fullname VARCHAR(100) NOT NULL 
            )
        """
        self.execute(sql)

    def plans_day_table(self):
        sql = """
            CREATE TABLE IF NOT EXISTS tasks(
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id BIGINT,
            task TEXT,
            is_completed BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """ 
        self.execute(sql)

    def register_user(self, telegram_id: int, fullname: str) -> None:
        sql = """
            INSERT INTO users (telegram_id, fullname) VALUES (%s, %s)
        """ 
        self.execute(sql=sql, args=(telegram_id, fullname), commit=True)


    def get_user(self, telegram_id: str):
        sql = """
             SELECT * FROM users WHERE telegram_id = %s
        """
        return self.execute(sql=sql, args=(telegram_id,), fetchone=True)

    def expenses_table(self):
        sql = """
           CREATE TABLE IF NOT EXISTS expenses (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        user_id BIGINT,                     
                        amount DECIMAL(10, 2),               
                        category VARCHAR(100),               
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
            )
        """
        self.execute(sql)

    def add_expense(self, user_id: int, amount: float, category: str) -> None:
        sql = """
            INSERT INTO expenses (user_id, amount, category) VALUES (%s, %s, %s)
        """
        self.execute(sql=sql, args=(user_id, amount, category), commit=True)

    def add_task(self, user_id: int, task: str) -> None:
        sql = """
            INSERT INTO tasks (user_id, task) VALUES (%s, %s)
        """
        self.execute(sql=sql, args=(user_id, task), commit=True)

    def get_expenses_report(self, user_id: int)->list:
        sql = """
            SELECT category, SUM(amount) as total 
            FROM expenses 
            WHERE user_id = %s AND DATE(created_at) = CURDATE()
            GROUP BY category
        """
        result =  self.execute(sql=sql, args=(user_id,), fetchall=True)
        return result if result else []

    def get_user_tasks(self, user_id: int) -> list:
        sql = """
            SELECT id, task, is_completed FROM tasks WHERE user_id = %s ORDER BY id DESC
            """
        return self.execute(sql=sql, args=(user_id,) , fetchall=True)



db = Database(
    db_name     = env.str("DB_NAME"),
    db_user     = env.str("DB_USER"),
    db_password = env.str("DB_PASSWORD"),
    db_host     = env.str("DB_HOST"),
    db_port     = env.int("DB_PORT"),
)