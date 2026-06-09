"""
Plugin to dump messages to standard output
"""
import typing
from paths import UrlCompatible,asUrl,Url
import sys
from messageStream import MessageSink,Message


FileSinkOutputType=typing.Literal["plain","json"]


class FileSinkPlugin(MessageSink):
    """
    A plugin to dump messages to a file or standard output.
    """
    def __init__(self,
        f:typing.Union[None,typing.IO[str],UrlCompatible]=None,
        outputType:FileSinkOutputType="json"):
        """
        :param f: A file-like object to write to, filename or url,
            or None to write to standard output
            can manually specify stdout with the string "STDOUT" or "STDERR"
        """
        super().__init__()
        self.outputType:FileSinkOutputType=outputType
        if f is None:
            self.f=sys.stdout
        elif not hasattr(f,"write"):
            f=typing.cast(UrlCompatible,f)
            if isinstance(f,str) and f=="STDOUT":
                self.f=sys.stdout
            elif isinstance(f,str) and f=="STDERR":
                self.f=sys.stderr
            else:
                f=asUrl(f)
        self.f:typing.Union[typing.IO[str],Url]=f # type: ignore

    def _process(self,message:Message)->None:
        """
        Process a new incoming message
        """
        if self.outputType=="plain":
            print(message.content,file=self.f)
        else:
            print(message.jsonStr,file=self.f)
