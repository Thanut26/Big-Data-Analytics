from mrjob.job import MRJob


class MapReduceInvertedIndex(MRJob):

  def mapper(self, _, line):
    data = line.strip().split(',')
    if data[0] == 'status_id' or len(data) < 4:
      return
    status_type = data[1].strip()
    num_reactions = data[3].strip()
    yield status_type, num_reactions

  def reducer(self, key, values):
    val_list = list(values)
    yield key, val_list


if __name__ == '__main__':
  MapReduceInvertedIndex.run()