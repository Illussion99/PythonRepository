# Protocol description:
# TYPE|LOGIN|DATA

from enum import Enum

PORT = 8080

class ProcotolType(Enum):
    LOGIN = 1
    LOGOUT = 2
    USERS = 3
    MESSAGE = 4

class Protocol():

    def __init__(self, login):

        self._proto_template = "{}|{}|{}"
        #TODO: sanitize _login
        self._login = login
        self._user_list = list()


    def login(self):

        return self._proto_template.format(
            ProcotolType.LOGIN.value, 
            self._login)


    def logout(self):

        return self._proto_template.format(
            ProcotolType.LOGOUT.value, 
            self._login)


    def return_users(self, users= ""):

        return self._proto_template.format(
            ProcotolType.USERS.value, 
            self._login,
            users)

    def send_message(self, message):
        
        if not isinstance(message, str):
            print("\nERROR! incorrect message type, use type: 'str'\n")
            return None
        
        else:
            return self._proto_template.format(
                ProcotolType.MESSAGE.value, 
                self._login,
                message)

    def parse_string(self, message_string):

        if not isinstance(message_string, str):

            print("\nERROR! incorrect message type, use type: 'str'\n")
            return None
        
        else:

            message_string = message_string.split("|")

            if (len(message_string) < 2) or (len(message_string) > 3):
                print("\nERROR! Incorrect message format, use format: 'a|b|c'\n")
                return None

            if message_string[0] == ProcotolType.LOGIN.value:
                self._user_list.append(message_string[1])
                return (ProcotolType.LOGIN, f"User {str(message_string[1])} logged in")
                
            elif message_string[0] == ProcotolType.LOGOUT.value:
                if message_string[1] in self._user_list:
                    self._user_list.remove(message_string[1])
                    return (ProcotolType.LOGOUT, f"User {str(message_string[1])} logged out")
                else:
                    print("\nERROR! User not found\n")
                    return None

            elif message_string[0] == ProcotolType.USERS.value:
                if len(self._user_list) == 0:
                    print("\nERROR! No users found\n")
                    return None
                else:
                    return ((ProcotolType.USERS), str(self._user_list))

            elif message_string[0] == ProcotolType.MESSAGE.value:
                if isinstance(message_string[1], str, message_string[2], str):
                    return ((ProcotolType.MESSAGE), message_string[1], message_string[2])
                else:
                    print("\nERROR! message[1] or message[2] isn't type 'str'\n")
                    return None
                