#!/usr/bin/env bash
# PX4 SITL (SIH quad) at the DBVF course, Churchville MD.
# H is approximate: the Google Earth view center. Replace it with the H you measure.
docker run --rm -it \
  -e PX4_SIM_MODEL=sihsim_quadx \
  -e PX4_HOME_LAT=39.568112 \
  -e PX4_HOME_LON=-76.206756 \
  -e PX4_HOME_ALT=118.5 \
  px4io/px4-sitl:latest