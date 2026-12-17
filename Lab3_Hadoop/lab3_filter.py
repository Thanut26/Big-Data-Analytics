from mrjob.job import MRJob


class MapReduceFilter(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'status_id' or len(data) < 4:
      return
    status_type = data[1].strip()
    date_str = data[2].strip()
    year = date_str.split(' ')[0].split('/')[-1]
    try:
      num_reactions = int(data[3].strip())
      if year == '2018' and num_reactions > 2000:
        yield status_type, num_reactions
    except ValueError:
      return


if __name__ == '__main__':
  MapReduceFilter.run()