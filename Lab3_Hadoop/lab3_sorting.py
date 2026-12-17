from mrjob.job import MRJob


class MapReduceSorting(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'status_id' or len(data) < 4:
      return
    date_str = data[2].strip()
    year = date_str.split(' ')[0].split('/')[-1]
    try:
      num_reactions = int(data[3].strip())
      if num_reactions > 3000 and len(year) == 4 and year.isdigit():
        yield year, num_reactions
    except ValueError:
      return

  def reducer(self, key, values):
    yield key, sorted(list(values))


if __name__ == '__main__':
  MapReduceSorting.run()