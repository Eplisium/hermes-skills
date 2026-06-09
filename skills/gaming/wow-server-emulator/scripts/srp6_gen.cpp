// srp6_gen.cpp - Uses TC's own SRP6::MakeRegistrationData to compute salt+verifier bit-exactly
// Build: g++ -std=c++20 srp6_gen.cpp -I src/common -I src/server -L build/src/common -lcommon ... -lboost_system -lssl -lcrypto -o srp6_gen
// Simplified: link all common libs from build dir

#include "SRP6.h"
#include "Util.h" // for Utf8ToUpperOnlyLatin
#include <iostream>
#include <iomanip>
#include <string>

int main(int argc, char** argv)
{
    if (argc != 3) {
        std::cerr << "Usage: " << argv[0] << " <username> <password>\n";
        return 1;
    }
    std::string username = argv[1];
    std::string password = argv[2];

    // MUST uppercase first (AccountMgr does this)
    Utf8ToUpperOnlyLatin(username);
    Utf8ToUpperOnlyLatin(password);

    auto [salt, verifier] = Trinity::Crypto::SRP6::MakeRegistrationData(username, password);

    std::cout << "Username (uppercased): " << username << "\n";
    std::cout << "Password (uppercased): " << password << "\n";
    std::cout << "Salt (hex):     ";
    for (uint8_t b : salt) std::cout << std::hex << std::setw(2) << std::setfill('0') << std::uppercase << (int)b;
    std::cout << "\n";
    std::cout << "Verifier (hex): ";
    for (uint8_t b : verifier) std::cout << std::hex << std::setw(2) << std::setfill('0') << std::uppercase << (int)b;
    std::cout << "\n";
    return 0;
}
