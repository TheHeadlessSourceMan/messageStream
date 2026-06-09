
"""
A MessageOrigin represents the source of a message.
This implies a sender on a specific source,
such as "Alice on Twitter" or "Bob on Gmail".
"""
from hashlib import sha256
import json
from messageSource import MessageSource


class MessageOrigin:
    """
    A MessageOrigin represents the source of a message.
    This implies a sender on a specific source,
    such as "Alice on Twitter" or "Bob on Gmail".
    """

    def __init__(self,source:MessageSource,sender:str):
        self.source:MessageSource=source
        self.sender:str=sender

    @property
    def uid(self)->str:
        """
        A unique identifier for this origin,
        which can be used to identify the sender across
        different messages.
        """
        return sha256((self.sender+self.source.name).encode()).hexdigest()

    @property
    def jsonStr(self)->str:
        """
        Returns a JSON string representation of this source.
        """
        return json.dumps(self.json)
    @jsonStr.setter
    def jsonStr(self,jsonStr:str)->None:
        """
        Loads the source's properties from a JSON string.
        """
        jsonObj=json.loads(jsonStr)
        self.json=jsonObj
    @property
    def json(self)->dict:
        """
        Get json-compatible dict
        """
        return {
            "source":self.source.name,
            "sender":self.sender}
    @json.setter
    def json(self,jsonObj:dict)->None:
        """
        Loads the source's properties from a JSON-compatible dict.
        """
        self.source=jsonObj["source"]
        self.sender=jsonObj["sender"]

    @property
    def name(self):
        """
        same as sender
        """
        return self.sender

    def __str__(self):
        return f"{self.sender} on {self.source.name}"
