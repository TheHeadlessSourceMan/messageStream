"""
A class to manage message sources.
"""
import datetime
import json
from pathlib import Path
from messageSource import MessageSource
from messageSink import MessageSink


class MessageStream:
    """
    Manage the flow of messages from sources, to sinks.
    """
    def __init__(self):
        self.sources:list[MessageSource]=[]
        self.sinks:list[MessageSink]=[]
        self._state={}
        self.filename=Path(__file__).parent/"data"/"settings.json"
        self.loadSources()

    def addSource(self,source:MessageSource):
        """
        Adds a message source to the system.
        """
        self.sources.append(source)
        self.saveSources()

    def loadSources(self):
        """
        Loads the list of sources from a JSON file.
        """
        if self.filename.exists():
            data=self.filename.read_text()
            jsonDict=json.loads(data)
            for sourceDict in jsonDict.get("sources", []):
                source=MessageSource.json=sourceDict
                self.sources.append(source)
            for sinkDict in jsonDict.get("sinks", []):
                sink=MessageSink.json=sinkDict
                self.sinks.append(sink)

    def saveSources(self):
        """
        Saves the list of sources to a JSON file.
        """
        self.filename.write_text(json.dumps([source.jsonStr for source in self.sources]))

    def processNewMessages(self):
        """
        Retrieves messages from all sources and processes them.
        This method can be called periodically to fetch new messages
        and apply filters or other processing logic.
        """
        lastRead=datetime.datetime.fromtimestamp(0)
        for source in self.sources:
            messages=source.getMessages(since=lastRead)
            lastRead=datetime.datetime.now()
            for message in messages:
                message.recievedTime=lastRead
                for reader in self.sinks:
                    reader.process(message)
    __call__=processNewMessages
