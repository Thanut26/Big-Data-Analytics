from mrjob.job import MRJob


class MapReduceAverage(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'status_id' or len(data) < 4:
      return
    status_type = data[1].strip()
    try:
      num_reactions = float(data[3].strip())
      yield status_type, num_reactions
    except ValueError:
      return

  def reducer(self, key, values):
    lval = list(values)
    yield key, round(sum(lval) / len(lval), 2)


if __name__ == '__main__':
  MapReduceAverage.run()