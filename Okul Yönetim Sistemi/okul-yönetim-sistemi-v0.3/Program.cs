using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Identity;
using Microsoft.Data.SqlClient;
using System.Data;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllersWithViews(o => o.Filters.Add(new AutoValidateAntiforgeryTokenAttribute()));
builder.Services.AddAuthentication("Kampus").AddCookie("Kampus", o => {
    o.LoginPath = "/Home/Giris";
    o.Cookie.Name = "KampusMarmara03";
});
builder.Services.AddAuthorization();
builder.Services.AddScoped<Db>();
var app = builder.Build();
using (var db = new Db()) db.Install();
app.UseStaticFiles();
app.UseAuthentication();
app.UseAuthorization();
app.MapDefaultControllerRoute();
app.Run();

public sealed class Db : IDisposable
{
    readonly SqlConnection connection = new(@"Server=(localdb)\MSSQLLocalDB;Database=master;Integrated Security=true;TrustServerCertificate=true");
    public readonly PasswordHasher<string> Hasher = new();
    public Db() => connection.Open();
    public void Dispose() => connection.Dispose();
    public DataTable Query(string sql, params object[] args)
    {
        using var cmd = connection.CreateCommand();
        cmd.CommandTimeout=120;
        cmd.CommandText = sql;
        for(int i=0;i<args.Length;i++) cmd.Parameters.AddWithValue("@p"+i,args[i] ?? DBNull.Value);
        using var reader = cmd.ExecuteReader();
        var table = new DataTable();
        if(reader.FieldCount>0) table.Load(reader);
        return table;
    }
    public void Install()
    {
        var script = File.ReadAllText(Path.Combine(AppContext.BaseDirectory,"Database","Kurulum.sql"));
        foreach(var part in System.Text.RegularExpressions.Regex.Split(script,@"(?m)^GO\s*$"))
            Query(part);
        foreach(DataRow row in Query("SELECT Id,Hesap FROM Kullanicilar WHERE SifreHash IS NULL AND Hesap IN ('admin','ogrenci','hoca')").Rows)
            Query("UPDATE Kullanicilar SET SifreHash=@p0 WHERE Id=@p1 AND SifreHash IS NULL",
                Hasher.HashPassword((string)row["Hesap"],"Kampus!26"),row["Id"]);
    }
    public void SelectCampus() => connection.ChangeDatabase("KampusMarmara03");
}
