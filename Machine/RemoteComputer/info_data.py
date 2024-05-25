

import pickle

machine_info = {
  'machine_name': 'test_machine',
  'available_figi': 9,
  'algs_db_info':  ['127.0.0.1', 3306, 'root', 'mysql_pass', 'algs_db'],
}

# pickle.dump(info, open('info.dat', 'wb'))