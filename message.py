"""
A single message in the system, 
which was received through a MessageSource
and will be sent through a MessageFilter
and then ultimately arrive at a MessageReader.
"""
import typing
import json
from paths import Url,UrlCompatible
import datetime
from messageOrigin import MessageOrigin
from hashlib import sha256


class Message:
    """
    A single message in the system, 
    which was received through a MessageSource
    and will be sent through a MessageFilter
    and then ultimately arrive at a MessageReader.
    """
    def __init__(self,
        origin:MessageOrigin,
        recievedTime:datetime.datetime,
        name:str,
        content:str,
        sentTime:datetime.datetime,
        link:typing.Optional[UrlCompatible]=None,
        uid:str='',
        tags:typing.Optional[list[str]]=None,
        categories:typing.Optional[list[str]]=None,
        attributes:typing.Optional[typing.Dict[str,typing.Any]]=None):
        """ """
        self.origin:MessageOrigin=origin
        self.recievedTime:datetime.datetime=recievedTime
        self.name:str=name
        self.content:str=content
        self.link:typing.Optional[Url]=Url(link) if link else None
        self.sentTime:datetime.datetime=sentTime
        if not uid:
            uid=sha256((self.origin.uid+self.name+self.content).encode()).hexdigest()
        self.uid:str=uid
        self.tags:list[str]=[]
        if tags:
            self.tags.extend(tags)
        self.categories:list[str]=[]
        if categories:
            self.categories.extend(categories)
        self.attributes:typing.Dict[str,typing.Any]={}
        if attributes:
            self.attributes.update(attributes)
        self.read:bool=False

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
            "origin":self.origin.json,
            "uid":self.uid,
            "recievedTime":self.recievedTime.isoformat(),
            "name":self.name,
            "content":self.content,
            "link":self.link,
            "sentTime":self.sentTime.isoformat(),
            "tags":self.tags,
            "categories":self.categories,
            "attributes":self.attributes,
            "read":self.read}
    @json.setter
    def json(self,jsonObj:dict)->None:
        """
        Loads the source's properties from a JSON-compatible dict.
        """
        self.origin=MessageOrigin(**jsonObj["origin"])
        self.recievedTime=datetime.datetime.fromisoformat(jsonObj["recievedTime"])
        self.name=jsonObj["name"]
        self.content=jsonObj["content"]
        self.link=Url(jsonObj["link"]) if jsonObj["link"] else None
        uid=jsonObj.get("uid")
        if not uid:
            uid=sha256((self.origin.uid+self.name+self.content).encode()).hexdigest()
        self.uid=uid
        self.sentTime=datetime.datetime.fromisoformat(jsonObj["sentTime"])
        self.tags=jsonObj["tags"]
        self.categories=jsonObj["categories"]
        self.attributes=jsonObj["attributes"]
        self.read=jsonObj["read"]
        self.hash=self.uid+self.origin.uid+self.name+self.content

    def delete(self):
        """
        Deletes this message from its source.
        """
        self.origin.source.deleteMessage(self)

    def markRead(self):
        """
        Marks this message as read.
        """
        self.origin.source.markRead(self)
        self.read = True
