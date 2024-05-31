import numpy as np

from DataBasesStruct.databases import DataBases
from Machine.RemoteComputer.info_data import lcp_stv_sl_list
from other_vars import DataBaseInfo


class LCPSPVSL_DB(DataBases):
  columns = ['pred', 'pv_p', 'pv_n', 'sum']
  types = {}

  def __init__(self, figi: str):
    db_info = DataBaseInfo(*lcp_stv_sl_list, self.columns, self.types)
    self.figi = figi
    table_name = f'lcp_stv_sl_{self.figi}'
    super().__init__(table_name=table_name,
                     database_info=db_info)

  def collect_results(self):
    result = np.array(
      self.load(params='order by pv_p, pv_n')
    )
  def update_sums(self):
    self.stocks_cursor.execute(f'''
update {self.table_name} as table1
inner join ( select pred,
pv_p, pv_n, sum(`sum`) as this_sum
from {self.table_name}
group by pred, pv_p, pv_n
) as tables2
on (table1.pred = table2.pred and table1.pv_p = table2.pv_p and table1.pv_n = table2.pv_n)
set table1.`sum` = table1.`sum` + table2.`sum`
''')
    self.stocks_connection.commit()
  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
pred tinyint not null,
pv_p double not null,
pv_n double not null,
sum double not null
)''')
    self.stocks_connection.commit()

if __name__ == '__main__':
  figi = 'bbg006l8g4h1'
  r = LCPSPVSL_DB(figi)