from mrjob.job import MRJob


class MapReduceLeftJoin(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'Table' or len(data) < 2:
      return
    status_id = data[1].strip()
    yield status_id, data

  def reducer(self, key, values):
    list_fb2 = []
    list_fb3 = []

    for val in values:
      if val[0].strip() == 'FB2':
        list_fb2.append(val)
      elif val[0].strip() == 'FB3':
        list_fb3.append(val)

    for v1 in list_fb2:
      if len(list_fb3) > 0:
        for v2 in list_fb3:
          yield None, v1 + v2
      else:
        yield None, v1


if __name__ == '__main__':
  MapReduceLeftJoin.run()