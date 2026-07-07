class UserAlreadyExistsError(Exception):
    def __init__(self, username: str):
        self.username = username
        super().__init__("User already exists")


class UserNotFoundError(Exception):
    def __init__(self, user_id: str):
        self.user_id = user_id
        super().__init__("User not found")


class MissingAuthorizationHeaderError(Exception):
    def __init__(self):
        super().__init__("Missing Authorization header")


class InvalidBearerTokenError(Exception):
    def __init__(self):
        super().__init__("Expected valid Bearer token")


class UserCannotLoginError(Exception):
    def __init__(self):
        super().__init__("Invalid username or password")


class InvalidPasswordError(Exception):
    def __init__(self):
        super().__init__("Invalid username or password")
