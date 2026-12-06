// Implementation 4: C++ ROOT RDataFrame. Usage: dimuon input output threads
#include <ROOT/RDataFrame.hxx>
#include <cmath>
#include <fstream>
#include <iostream>
#include <string>

using ROOT::RVecF;

// Same formula and operation order as src/physics.py, in double
double invariant_mass(const RVecF &pt, const RVecF &eta, const RVecF &phi, const RVecF &m)
{
   double pt1 = pt[0], eta1 = eta[0], phi1 = phi[0], m1 = m[0];
   double pt2 = pt[1], eta2 = eta[1], phi2 = phi[1], m2 = m[1];
   double px1 = pt1 * std::cos(phi1), py1 = pt1 * std::sin(phi1), pz1 = pt1 * std::sinh(eta1);
   double px2 = pt2 * std::cos(phi2), py2 = pt2 * std::sin(phi2), pz2 = pt2 * std::sinh(eta2);
   double e1 = std::sqrt(px1 * px1 + py1 * py1 + pz1 * pz1 + m1 * m1);
   double e2 = std::sqrt(px2 * px2 + py2 * py2 + pz2 * pz2 + m2 * m2);
   double px = px1 + px2, py = py1 + py2, pz = pz1 + pz2, e = e1 + e2;
   return std::sqrt(e * e - (px * px + py * py + pz * pz));
}

int main(int argc, char **argv)
{
   if (argc != 4) {
      std::cerr << "usage: dimuon input output threads\n";
      return 1;
   }
   ROOT::EnableImplicitMT(std::stoi(argv[3]));
   ROOT::RDataFrame df("Events", argv[1]);
   auto sel = df.Filter([](unsigned n) { return n == 2; }, {"nMuon"})
                 .Filter([](const ROOT::RVecI &q) { return q[0] + q[1] == 0; }, {"Muon_charge"})
                 .Define("mass", invariant_mass, {"Muon_pt", "Muon_eta", "Muon_phi", "Muon_mass"});
   auto n = sel.Count();
   auto h = sel.Histo1D<double>({"h", "", 30000, 0.25, 300.0}, "mass"); // must match configs/default.yaml
   std::ofstream out(argv[2]);
   for (int i = 1; i <= h->GetNbinsX(); ++i)
      out << (long long)h->GetBinContent(i) << "\n";
   std::cout << "selected " << *n << " in_range " << (long long)h->Integral() << " below "
             << (long long)h->GetBinContent(0) << " above " << (long long)h->GetBinContent(h->GetNbinsX() + 1) << "\n";
}
