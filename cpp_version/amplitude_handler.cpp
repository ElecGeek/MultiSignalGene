#include "amplitude_handler.hxx"
#include <iostream>
using namespace std;

amplitude_handler::amplitude_handler(const unsigned short&sample_rate_K):
  volume( 255 ), polarity( false ),
  requested_ampl( 0 ), amplitude25( 0 ),
  slewrate( 98304 / sample_rate_K ),
  sample_rate_K( sample_rate_K )
{}


