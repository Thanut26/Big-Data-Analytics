from mrjob.job import MRJob


class MapReduceDistinct(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'status_id' or len(data) < 3:
      return
    date_time = data[2].strip()
    date_only = date_time.split(' ')[0]
    year = date_only.split('/')[-1]
    if year == '2018':
      yield date_only, None

  def reducer(self, key, values):
    yield key, None


if __name__ == '__main__':
  MapReduceDistinct.run()