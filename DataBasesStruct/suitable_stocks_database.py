from DataBasesStruct.databases import DEFDBARGS, DataBases
from other_vars import PrintTest, DataBaseInfo

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class MetaSuitableDBCache(type):
  __meta_db_storage = {}

  def __call__(cls: "SuitableStocksDataBase",
               *,
               table_name: str = 'stocks_info',
               database_info: DataBaseInfo = None) -> "SuitableStocksDataBase":
    columns = ['figi', 'good', 'verified']
    types = {
      'figi': str,
      'good': bool,
      'verified': bool,
    }
    if database_info is None:
      database_info = DataBaseInfo(*DEFDBARGS, columns, types)
    key = database_info.get_key()
    if key not in MetaSuitableDBCache.__meta_db_storage:
      obj = object.__new__(cls)
      obj.__init__(table_name=table_name,
                   database_info=database_info)
      MetaSuitableDBCache.__meta_db_storage[key] = obj
    return MetaSuitableDBCache.__meta_db_storage[key]


class SuitableStocksDataBase(DataBases, metaclass=MetaSuitableDBCache):
  def __init__(self,
               *,
               table_name: str = None,
               database_info: DataBaseInfo = None):
    print("YES")
    super().__init__(table_name=table_name,
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
figi varchar(30) not null,
good boolean not null,
verified boolean not null
)''')
    self.stocks_connection.commit()

  def fill_info_table(self, info):
    t = self.load()
    if t:
      return
    if input("WARNING fill_info_table (y/n)?") != 'y':
      return

    val = []
    for i in info:
      if i['type'] == 'shares':
        val.append([i['figi'], False, False])
    self.dump(val)


if __name__ == '__main__':

  if TESTMODE:
    f = SuitableStocksDataBase()
    # f.change({"verified": 0}, params=f"`figi` = '{'BBG000R8ZVD1'.lower()}'")
    #
    # print(f.load(params=f"where figi='BBG000R8ZVD1'"))
