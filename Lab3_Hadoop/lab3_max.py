from mrjob.job import MRJob
from mrjob.step import MRStep


class MapReduceMax(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'status_id' or len(data) < 3:
      return
    status_type = data[1].strip()
    date_str = data[2].strip()
    year = date_str.split(' ')[0].split('/')[-1]
    if len(year) == 4 and year.isdigit():
      yield (year, status_type), 1

  def reducer_count(self, key, values):
    yield key[0], (sum(values), key[1])

  def reducer_max(self, key, values):
    yield key, max(values)

  def steps(self):
    return [
        MRStep(mapper=self.mapper, reducer=self.reducer_count),
        MRStep(reducer=self.reducer_max),
    ]


if __name__ == '__main__':
  MapReduceMax.run()