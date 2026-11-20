#include <yaml-cpp/yaml.h>
#include <Python.h>
#include <pybind11/pybind11.h>


int load(const std::string)
{
    return 1;
}

PYBIND11_MODULE(check_internal, m)
{
    m.add("load", &load)
}