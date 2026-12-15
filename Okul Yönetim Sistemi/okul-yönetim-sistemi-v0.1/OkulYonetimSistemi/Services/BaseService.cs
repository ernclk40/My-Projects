using System.Data;
using Microsoft.Data.SqlClient;
using OkulYonetimSistemi.Data;

namespace OkulYonetimSistemi.Services
{
    public abstract class BaseService
    {
        protected DataTable TabloGetir(string sql, params SqlParameter[] parametreler)
        {
            return DatabaseHelper.SorguCalistir(sql, parametreler);
        }

        protected int SorguYurut(string sql, params SqlParameter[] parametreler)
        {
            return DatabaseHelper.KomutCalistir(sql, CommandType.Text, parametreler);
        }

        protected int ProsedurYurut(string prosedurAdi, params SqlParameter[] parametreler)
        {
            return DatabaseHelper.KomutCalistir(prosedurAdi, CommandType.StoredProcedure, parametreler);
        }
    }
}
