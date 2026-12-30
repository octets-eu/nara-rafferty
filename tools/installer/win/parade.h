// parade.cpp: figures of Empire Day out of the folder with assets0 to assets3.pk3; throws std::runtime_error with a sentence for the player
#pragma once
#include <filesystem>
#include <memory>
#include <string>
#define PARADE_VERSION "1"          // as in ../parade.swift: a new number makes every computer build the figures again
void makeParade( const std::filesystem::path &dir, const std::filesystem::path &file );
