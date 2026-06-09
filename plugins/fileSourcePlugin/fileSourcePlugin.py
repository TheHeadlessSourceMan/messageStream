"""
Plugin to get messages from a json file or standard input
"""
import typing
import sys
import json
import datetime
from paths import Url,UrlCompatible,asUrl
from messageStream import MessageSource,MessageOrigin,Message


class FileSourcePlugin(MessageSource):
    """
    Plugin to get messages from a json file or standard input
    """
    def __init__(self,f:typing.Union[None,typing.IO[str],UrlCompatible]=None):
        """
        :param f: A file-like object to read from, or None to read from standard input
        """
        super().__init__()
        if f is None:
            self.f=sys.stdin
        elif not hasattr(f,"read"):
            f=typing.cast(UrlCompatible,f)
            if isinstance(f,str) and f=="STDIN":
                self.f=sys.stdin
            else:
                f=asUrl(f)
        self.f:typing.Union[typing.IO[str],Url]=f # type: ignore

    def _getMessages(self,since:datetime.datetime)->list[Message]:
        """
        Retrieves messages from the source.
        This method should be implemented by subclasses to fetch messages
        according to the specific API or protocol of the source.
        """
        data=json.loads(self.f.read())
        now=datetime.datetime.now()
        messages=[]
        for jsonMessage in data:
            originJson=jsonMessage.get("origin","")
            origin=MessageOrigin(
                originJson.get("source","fileSourcePlugin"),
                originJson.get("sender",self.f.name))
            message=Message(origin,now,'','',now)
            message.json=jsonMessage
            if message.recievedTime>=since:
                messages.append(message)
        return messages

    def _deleteMessage(self,message:Message)->None:
        """
        Deletes a message from the source.
        This method should be implemented by subclasses to delete messages
        according to the specific API or protocol of the source.
        """

    def _markRead(self,message:Message)->None:
        """
        Marks a message as read in the source.
        This method should be implemented by subclasses to mark messages as read
        according to the specific API or protocol of the source.
        """
