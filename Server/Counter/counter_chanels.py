from connection_utils import ForChannel
from other_vars import PrintTest

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class ServerTwicePredictionChanel(ForChannel):
  def __init__(self):
    ...

  async def start(self):
    await self.wait_connection()
    ...
