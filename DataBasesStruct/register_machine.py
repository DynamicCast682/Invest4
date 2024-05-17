from DataBasesStruct.databases import DataBases, DEFDBARGS
from other_vars import DataBaseInfo, PrintTest, selected_one

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}

class RegisterMachineDB(DataBases):
  columns = ['figi', 'machine_name']
  types = {
    'figi': str,
    'machine_name': str,
  }

  def __init__(self):
    database_info = DataBaseInfo(*DEFDBARGS, self.columns, self.types)
    super().__init__(table_name='register_machines',
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
figi varchar(100) not null,
machine_name varchar(100) not null
)
''')
    self.stocks_connection.commit()

  def machine_name_by_figi(self, figi: str):
    sp = selected_one(self.load(select='figi', params=f"where `figi`='{figi.upper()}'"))
    if sp:
      return sp[0]
    return None

if __name__ == "__main__":
  # RegisterMachineDB().create_table()

  print(RegisterMachineDB().machine_name_by_figi('bbg006l8gs4h1'))
  ...