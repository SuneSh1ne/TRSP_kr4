class CustomExceptionA(Exception):
    """
    Пользовательское исключение A
    Используется когда не выполняется определенное бизнес-условие
    HTTP статус: 400 Bad Request
    """
    def __init__(self, detail: str = "Не выполнено бизнес-условие"):
        self.detail = detail
        self.status_code = 400  # Bad Request
        super().__init__(self.detail)

class CustomExceptionB(Exception):
    """
    Пользовательское исключение B
    Используется когда ресурс не найден
    HTTP статус: 404 Not Found
    """
    def __init__(self, detail: str = "Запрашиваемый ресурс не найден"):
        self.detail = detail
        self.status_code = 404  # Not Found
        super().__init__(self.detail)