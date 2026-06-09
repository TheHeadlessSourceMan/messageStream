"""
A class that watches for new messages from a message source and processes them.
This class should be implemented by subclasses to define how to watch for messages
and how to process them according to the specific requirements of the application.
"""
from hashlib import sha256
import typing
from abc import abstractmethod
import json
from message import Message
from messageFilter import MessageFilter
from stateTracker import StateTracker


class MessageSink:
    """
    A class that watches for new messages from a message source and processes them.
    This class should be implemented by subclasses to define how to watch for messages
    and how to process them according to the specific requirements of the application.
    """
    def __init__(self):
        self.name:str=""
        self.config:dict={}
        # Unlike MessageSource, these filters are applied just before
        # processing a message, and should avoid modifying the message.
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
    def _process(self,message:Message)->None:
        """
        Process a new incoming message
        """

    def process(self,message:Message)->None:
        """
        Process a new incoming message
        """
        for messageFilter in self.filters:
            if not messageFilter.applyTo(message):
                return
        self._process(message)
    add=process
    append=process
    __call__=process
