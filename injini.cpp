extern "C" {
    double hesabuJumlaBei(double beiKuuzia, int idadi) {
        return beiKuuzia * idadi;
    }

    double hesabuFaida(double beiKuuzia, double beiKununua, int idadi) {
        return (beiKuuzia - beiKununua) * idadi;
    }

    double hesabuDeni(double jumlaBei, double kiasiKilicholipwa) {
        double deni = jumlaBei - kiasiKilicholipwa;
        return (deni < 0) ? 0 : deni;
    }

    double hesabuFaidaKuu(double faidaGhafi, double jumlaMatumizi) {
        return faidaGhafi - jumlaMatumizi;
    }
}
