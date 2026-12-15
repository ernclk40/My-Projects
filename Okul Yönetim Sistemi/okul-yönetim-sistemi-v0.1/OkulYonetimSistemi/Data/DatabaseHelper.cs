using System;
using System.Data;
using Microsoft.Data.SqlClient;

namespace OkulYonetimSistemi.Data
{
    public static class DatabaseHelper
    {
        public static string ConnectionString { get; set; } =
            @"Server=(localdb)\MSSQLLocalDB;Database=OkulYonetimDB;Trusted_Connection=True;TrustServerCertificate=True;";

        public static SqlConnection GetConnection()
        {
            return new SqlConnection(ConnectionString);
        }

        public static bool BaglantiTestEt(out string mesaj)
        {
            try
            {
                using var conn = GetConnection();
                conn.Open();
                mesaj = $"Bağlantı başarılı: {conn.DataSource} / {conn.Database}";
                return true;
            }
            catch (Exception ex)
            {
                mesaj = $"Bağlantı hatası: {ex.Message}";
                return false;
            }
        }

        public static DataTable SorguCalistir(string sql, params SqlParameter[] parametreler)
        {
            using var conn = GetConnection();
            using var cmd = new SqlCommand(sql, conn);
            if (parametreler != null && parametreler.Length > 0)
            {
                cmd.Parameters.AddRange(parametreler);
            }

            using var da = new SqlDataAdapter(cmd);
            var dt = new DataTable();
            da.Fill(dt);
            return dt;
        }

        public static int KomutCalistir(string sql, CommandType komutTipi = CommandType.Text, params SqlParameter[] parametreler)
        {
            using var conn = GetConnection();
            using var cmd = new SqlCommand(sql, conn)
            {
                CommandType = komutTipi
            };
            if (parametreler != null && parametreler.Length > 0)
            {
                cmd.Parameters.AddRange(parametreler);
            }

            conn.Open();
            return cmd.ExecuteNonQuery();
        }

        public static object? TekDegerGetir(string sql, params SqlParameter[] parametreler)
        {
            using var conn = GetConnection();
            using var cmd = new SqlCommand(sql, conn);
            if (parametreler != null && parametreler.Length > 0)
            {
                cmd.Parameters.AddRange(parametreler);
            }

            conn.Open();
            return cmd.ExecuteScalar();
        }
    }
}
