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


class SellerAlreadyExistsError(Exception):
    def __init__(self, username: str):
        self.username = username
        super().__init__("Seller already exists")


class SellerNotFoundError(Exception):
    def __init__(self, seller_id: str):
        self.seller_id = seller_id
        super().__init__("Seller not found")


class BuyerAlreadyExistsError(Exception):
    def __init__(self, username: str):
        self.username = username
        super().__init__("Buyer already exists")


class BuyerNotFoundError(Exception):
    def __init__(self, buyer_id: str):
        self.buyer_id = buyer_id
        super().__init__("Buyer not found")


class AdministratorAlreadyExistsError(Exception):
    def __init__(self, username: str):
        self.username = username
        super().__init__("Administrator already exists")


class AdministratorNotFoundError(Exception):
    def __init__(self, administrator_id: str):
        self.administrator_id = administrator_id
        super().__init__("Administrator not found")
