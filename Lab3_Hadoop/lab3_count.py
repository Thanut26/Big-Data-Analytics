from mrjob.job import MRJob


class MapReduceCount(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'status_id' or len(data) < 2:
      return
    status_type = data[1].strip()
    if status_type in ['photo', 'video', 'link', 'status']:
      yield status_type.capitalize(), 1

  def reducer(self, key, values):
    yield key, sum(values)


if __name__ == '__main__':
  MapReduceCount.run()