"""Which estimator class belongs to each stable experiment name."""
from estimators.cvm_reference import CVM
from estimators.exact import ExactSet
from estimators.hyperloglog import HyperLogLog
from estimators.kmv import KMV

ESTIMATORS = {
    "cvm": CVM,  # replace with the official implementation when it is ready
    "exact": ExactSet,
    "hll": HyperLogLog,
    "kmv": KMV,
}
