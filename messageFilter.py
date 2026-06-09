"""
Filter and disposition incoming messages.
"""
import typing
import json
from message import Message


MatchText=typing.Union[str,typing.Pattern]


class MessageFilter:
    """
    Filter and disposition incoming messages.
    """
    def __init__(self,
        name:str,
        actionDelete:bool=False,
        actionMarkRead:bool=False,
        actionTag:typing.Optional[str]=None,
        actionCategorize:typing.Optional[str]=None,
        actionAddAttribute:typing.Optional[typing.Tuple[str,typing.Any]]=None,
        actionIgnore:bool=False,
        matchName:typing.Optional[MatchText]=None,
        matchContent:typing.Optional[MatchText]=None,
        matchLink:typing.Optional[MatchText]=None,
        matchOrigin:typing.Optional[MatchText]=None):
        """ """
        self.name:str=name
        self.actionDelete:bool=actionDelete
        self.actionMarkRead:bool=actionMarkRead
        self.actionTag:typing.Optional[str]=actionTag
        self.actionCategorize:typing.Optional[str]=actionCategorize
        self.actionAddAttribute:typing.Optional[typing.Tuple[str,typing.Any]]=actionAddAttribute
        self.actionIgnore:bool=actionIgnore
        self.matchTitle:typing.Optional[MatchText]=matchName
        self.matchContent:typing.Optional[MatchText]=matchContent
        self.matchLink:typing.Optional[MatchText]=matchLink
        self.matchOrigin:typing.Optional[MatchText]=matchOrigin

    @property
    def jsonStr(self)->str:
        """
        Returns a JSON string representation of this source.
        """
        return json.dumps(self.json)
    @property
    def json(self)->dict:
        """
        Get json-compatible dict
        """
        return {
            "name":self.name,
            "actionDelete":self.actionDelete,
            "actionMarkRead":self.actionMarkRead,
            "actionTag":self.actionTag,
            "actionCategorize":self.actionCategorize,
            "actionAddAttribute":self.actionAddAttribute,
            "actionIgnore":self.actionIgnore,
            "matchName":self.matchTitle,
            "matchContent":self.matchContent,
            "matchLink":self.matchLink,
            "matchOrigin":self.matchOrigin}

    def canApplyTo(self,message:Message)->bool:
        """
        Check if this filter can be applied to the given message.
        """
        if self.matchTitle is not None:
            if isinstance(self.matchTitle,str):
                if self.matchTitle not in message.name:
                    return False
            elif self.matchTitle.match(message.name) is None:
                return False
        if self.matchContent is not None:
            if isinstance(self.matchContent,str):
                if self.matchContent not in message.content:
                    return False
            elif self.matchContent.match(message.content) is None:
                return False
        if self.matchLink is not None:
            link=str(message.link)
            if isinstance(self.matchLink,str):
                if self.matchLink not in link:
                    return False
            elif self.matchLink.match(link) is None:
                return False
        if self.matchOrigin is not None:
            if isinstance(self.matchOrigin,str):
                if self.matchOrigin not in message.origin.name:
                    return False
            elif self.matchOrigin.match(message.origin.name) is None:
                return False
        return True

    def forceApplyTo(self,message:Message)->bool:
        """
        Force the application of this filter to the given message,
        even if it does not match the criteria.

        returns False if the filter wants the message ignored
        from further processing.
        """
        if self.actionDelete:
            message.delete()
        if self.actionMarkRead:
            message.markRead()
        if self.actionTag is not None:
            message.attributes['tag']=self.actionTag
        if self.actionCategorize is not None:
            message.attributes['categorize']=self.actionCategorize
        if self.actionAddAttribute is not None:
            key, value = self.actionAddAttribute
            message.attributes[key]=value
        return self.actionIgnore

    def applyTo(self,message:Message)->bool:
        """
        returns False if the filter wants the message ignored
        from further processing.
        """
        if self.canApplyTo(message):
            return self.forceApplyTo(message)
        return True
    __call__=applyTo

    def __str__(self):
        return f"MessageFilter({self.name})"
