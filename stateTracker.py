"""
A StateTracker that is shared across all sources and sinks.
"""
import json
import threading
import time
import typing
from pathlib import Path


class HasUid(typing.Protocol):
    """
    A protocol for objects that have a unique identifier (uid).
    """
    @property
    def uid(self)->str:
        """
        A unique identifier for this object.
        """
        return ''


class StateTracker:
    """
    A class to track the state of a component with a unique identifier (uid).
    """
    def __init__(self,component:HasUid):
        self.uid=component.uid
        self._data:typing.Dict[str,typing.Any]=globalStateTracker.getTrackerData(self.uid)

    def get(self,key:str,default:typing.Any=None)->typing.Any:
        """
        Get a value from the state, with an optional default.
        """
        return self._data.get(key,default)

    def set(self,key:str,value:typing.Any)->None:
        """
        Set a value in the state.
        """
        if self._data.get(key)!=value:
            self._data[key]=value
            globalStateTracker.setTrackerData(self.uid,self._data)

    def __getitem__(self,key:str)->typing.Any:
        return self._data.get(key)

    def __setitem__(self,key:str,value:typing.Any)->None:
        self.set(key,value)


class GlobalStateTracker:
    """
    A StateTracker that is shared across all sources and sinks.
    """
    def __init__(self):
        self._state={}
        self._threadSave:typing.Optional[threading.Thread]=None
        self._threadSaveCountdown=0
        self.stateFilename=Path(__file__).parent/"data"/"state.json"
        self.loadState()

    def getTrackerData(self,uid:str)->typing.Dict[str,typing.Any]:
        """
        Get the state data for a specific uid.
        """
        return self._state.get(uid,{})

    def setTrackerData(self,uid:str,data:typing.Dict[str,typing.Any])->None:
        """
        Set the state data for a specific uid.
        """
        self._state[uid]=data
        self.saveState()

    def loadState(self):
        """
        Loads the state of the system from a JSON file.
        """
        if self.stateFilename.exists():
            data=self.stateFilename.read_text()
            self._state=json.loads(data)
        else:
            self._state={}

    def saveState(self):
        """
        Saves the state of the system to a JSON file.

        This does its thing in the background when it looks
        like writing is done.
        """
        self._threadSaveCountdown=0
        if self._threadSave is None:
            threading.Thread(target=self._saveState).start()

    def _saveState(self):
        """
        Saves the state of the system to a JSON file.
        """
        while self._threadSaveCountdown>0:
            time.sleep(0.005)
        self._threadSave=None
        self.stateFilename.write_text(json.dumps(self._state))
globalStateTracker=GlobalStateTracker()
