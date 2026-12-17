from mrjob.job import MRJob


class MapReduceBinning(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'status_id' or len(data) < 3:
      return
    status_type = data[1].strip()
    date_str = data[2].strip()
    year = date_str.split(' ')[0].split('/')[-1]
    if year == '2018':
      yield status_type, line.strip()


if __name__ == '__main__':
  MapReduceBinning.run()