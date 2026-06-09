"""
This is a base class for a source for messages,
such as an email service, a social media platform, or a messaging app.

Each source has its own unique name and credentials for authentication.
The source is responsible for sending and receiving messages,
as well as managing the connection to the service. 
"""
from hashlib import sha256
import typing
import json
from abc import abstractmethod
import datetime
from message import Message
from messageFilter import MessageFilter
from stateTracker import StateTracker


class MessageSource:
    """
    This is a base class for a source for messages,
    such as an email service, a social media platform, or a messaging app.
    
    Each source has its own unique name and credentials for authentication.
    The source is responsible for sending and receiving messages,
    as well as managing the connection to the service. 
    """
    def __init__(self):
        self.name:str
        self.config:dict
        self.filters:typing.List[MessageFilter]=[]
        self._state:StateTracker=StateTracker(self)

    @property
    def uid(self)->str:
        """
        A unique identifier for this source,
        which can be used to identify the source across
        different messages.
        """
        s=[self.name]
        for k,v in self.config.items():
            k=k.lower()
            if k in ['id','name','username','user','email']:
                s.append(f"{k}:{v}")
        return sha256((''.join(s)).encode()).hexdigest()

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
        filters=[filter.json for filter in self.filters]
        return {
            "plugin":self.__class__.__name__,
            "name":self.name,
            "config":self.config,
            "filters":filters}
    @json.setter
    def json(self,jsonObj:dict)->None:
        """
        Loads the source's properties from a JSON-compatible dict.
        """
        self.name=jsonObj["name"]
        self.config=jsonObj["config"]
        self.filters=[MessageFilter(**filter) for filter in jsonObj["filters"]]

    @abstractmethod
    def _getMessages(self,since:datetime.datetime)->list[Message]:
        """
        Retrieves messages from the source.
        This method should be implemented by subclasses to fetch messages
        according to the specific API or protocol of the source.
        """
        return []

    def applyFiltersTo(self,message:Message)->bool:
        """
        Applies the source's filters to the given message.

        Returns False if one of the filters said to ignore the message.
        """
        for messageFilter in self.filters:
            if not messageFilter.applyTo(message):
                return False
        return True

    def getFilteredMessages(self,
        since:datetime.datetime,
        filtered:bool=True
        )->typing.Generator[Message,None,None]:
        """
        Retrieves messages from the source...
        """
        for message in self._getMessages(since=since):
            scanned=self._state.get("scanned",[])
            if message in scanned:
                continue
            scanned.append(message)
            self._state.set("scanned",scanned)
            if filtered and self.applyFiltersTo(message):
                yield message
            else:
                yield message
        self._state['lastChecked']=datetime.datetime.now()
    getMessages=getFilteredMessages

    @abstractmethod
    def _deleteMessage(self,message:Message)->None:
        """
        Deletes a message from the source.
        This method should be implemented by subclasses to delete messages
        according to the specific API or protocol of the source.
        """

    def deleteMessage(self,message:Message)->None:
        """
        Deletes a message from the source.
        This method should be implemented by subclasses to delete messages
        according to the specific API or protocol of the source.
        """
        self._deleteMessage(message)

    @abstractmethod
    def _markRead(self,message:Message)->None:
        """
        Marks a message as read in the source.
        This method should be implemented by subclasses to mark messages as read
        according to the specific API or protocol of the source.
        """

    def markRead(self,message:Message)->None:
        """
        Marks a message as read in the source.
        This method should be implemented by subclasses to mark messages as read
        according to the specific API or protocol of the source.
        """
        self._markRead(message)
        message.read=True
